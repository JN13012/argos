import errno
import gzip
import hashlib
import io
import json
import os
import sqlite3
import sys
from contextlib import closing

import pytest
from argos.backend.core.lifecycle import archive
from argos.backend.core.lifecycle.archive import Kind, Request, State, capture, verify
from argos.backend.core.lifecycle.inventory import Unavailable
from argos.cli import main

_REVISION = "7" * 40


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _spec(files, *, links=None, kind=Kind.PACKAGE, closure="declared_complete"):
    return {
        "schema_version": 1,
        "kind": kind,
        "origin_revision": _REVISION,
        "closure": closure,
        "files": [
            {"path": path, "format": fmt, "role": role} for path, fmt, role in files
        ],
        "dependencies": links or [],
        "exclusions": [],
        "protected_ids": ["2" * 64],
    }


def _directory(root, name):
    result = root / name
    result.mkdir(mode=0o700)
    return result


@pytest.fixture
def store(tmp_path):
    source = _directory(tmp_path, "source")
    workspace = _directory(tmp_path, "workspace")
    path = source / "test.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(
            "CREATE TABLE parent(id PRIMARY KEY);"
            "CREATE TABLE child(id REFERENCES parent);"
            "INSERT INTO parent VALUES (42); INSERT INTO child VALUES (42);"
        )
    path.chmod(0o600)
    return source, workspace, path


@pytest.mark.parametrize("encoding", ["plain", "gzip"])
def test_capture_verify_restore_closure_and_repeatability(store, tmp_path, encoding):
    source, workspace, path = store
    knowledge = _directory(tmp_path, "knowledge")
    content = b"qualified document" * (300_000)
    (knowledge / "version.txt").write_bytes(content)
    linked = {
        "source": "data/test.sqlite",
        "destination": "docs/version.txt",
        "kind": "knowledge_citation",
        "expected_sha256": _sha(content),
    }
    original = path.read_bytes()
    before = path.stat()
    request = Request.parse(
        _spec(
            [
                ("data/test.sqlite", "sqlite", "data"),
                ("docs/version.txt", "opaque", "knowledge"),
            ],
            links=[linked],
        )
    )
    outcome = capture(
        workspace, {"data": source, "docs": knowledge}, request, encoding=encoding
    )
    identifier = outcome["manifest_id"]
    assert outcome["state"] == State.CREATED
    assert verify(workspace, identifier)["state"] == State.VERIFIED
    for label in ("first", "second"):
        assert (
            verify(workspace, identifier, restore_into=label)["state"]
            == State.RESTORE_TESTED
        )
        restored = workspace / f"isolated-{label}"
        assert (restored / "data/test.sqlite").read_bytes() == original
        assert (restored / "docs/version.txt").read_bytes() == content
        assert (restored / "data/test.sqlite").stat().st_mode & 0o777 == 0o400
        manifest = json.loads((restored / "manifest.json").read_bytes())
        assert manifest["request"]["dependencies"] == [linked]
        assert manifest["request"]["protected_ids"] == ["2" * 64]
    with pytest.raises(FileExistsError):
        verify(workspace, identifier, restore_into="first")
    assert (workspace / "isolated-first/data/test.sqlite").read_bytes() == original
    after = path.stat()
    assert after.st_mtime_ns == before.st_mtime_ns
    assert after.st_ctime_ns == before.st_ctime_ns
    assert after.st_atime_ns == before.st_atime_ns
    assert sorted(source.iterdir()) == [path]
    states = {
        json.loads(p.read_bytes())["state"]
        for p in (workspace / "catalog" / identifier).iterdir()
    }
    assert states == set(State)


def test_capture_blocks_active_sqlite_and_rejects_source_links(store):
    source, workspace, path = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    with closing(sqlite3.connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        with pytest.raises(Unavailable, match="sqlite_active"):
            capture(workspace, {"data": source}, request, encoding="plain")
        db.rollback()
        db.execute("PRAGMA journal_mode=WAL").fetchone()
    with pytest.raises(Unavailable, match="archive_sqlite_header_unavailable"):
        capture(workspace, {"data": source}, request, encoding="plain")
    os.link(path, source / "reused.sqlite")
    with pytest.raises(Unavailable, match="archive_source_unavailable"):
        capture(workspace, {"data": source}, request, encoding="plain")
    (source / "linked").symlink_to(workspace, target_is_directory=True)
    linked = Request.parse(_spec([("data/linked/test.sqlite", "sqlite", "data")]))
    with pytest.raises(OSError):
        capture(workspace, {"data": source}, linked, encoding="plain")
    assert list(workspace.glob("package-*")) == []
    assert list(workspace.glob(".stage-*/failure.json"))


def test_missing_cross_root_dependency_and_indeterminate_backup(store):
    source, workspace, _ = store
    linked = {
        "source": "data/test.sqlite",
        "destination": "docs/missing",
        "kind": "binding",
        "expected_sha256": "a" * 64,
    }
    with pytest.raises(Unavailable, match="dependency_missing"):
        Request.parse(
            _spec([("data/test.sqlite", "sqlite", "authority")], links=[linked])
        )
    with pytest.raises(Unavailable, match="closure_indeterminate"):
        Request.parse(
            _spec(
                [("data/test.sqlite", "sqlite", "authority")], closure="indeterminate"
            )
        )
    request = Request.parse(
        _spec(
            [("data/test.sqlite", "sqlite", "authority")],
            kind=Kind.BACKUP,
            closure="indeterminate",
            links=[{**linked, "destination": None, "expected_sha256": None}],
        )
    )
    identifier = capture(workspace, {"data": source}, request, encoding="plain")[
        "manifest_id"
    ]
    assert verify(workspace, identifier)["state"] == State.VERIFIED
    with pytest.raises(Unavailable, match="restore_indeterminate"):
        verify(workspace, identifier, restore_into="fail")
    assert not (workspace / "isolated-fail").exists()


def test_corruption_and_oversized_decoding_never_publish(store):
    source, workspace, _ = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    identifier = capture(workspace, {"data": source}, request, encoding="gzip")[
        "manifest_id"
    ]
    payload = next((workspace / f"package-{identifier}" / "payload").iterdir())
    payload.chmod(0o600)
    payload.write_bytes(b"corrupt")
    with pytest.raises(Unavailable, match="stored_fingerprint"):
        verify(workspace, identifier, restore_into="bad")
    assert not (workspace / "isolated-bad").exists()
    compressed = gzip.compress(b"x" * 300_000)
    payload.write_bytes(compressed)
    piece = archive.Piece(
        "data/test.sqlite", 0o600, 8, "0" * 64, len(compressed), _sha(compressed)
    )
    with archive._root(payload.parent.parent) as root:
        with pytest.raises(Unavailable, match="size_limit"):
            archive._decode(root, piece, "gzip", None)


def test_failure_during_restore_leaves_sources_and_existing_destination(
    store, monkeypatch
):
    source, workspace, path = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    identifier = capture(workspace, {"data": source}, request, encoding="plain")[
        "manifest_id"
    ]
    before = path.read_bytes()
    existing = _directory(workspace, "isolated-existing")
    sentinel = existing / "keep"
    sentinel.write_bytes(b"sentinel")

    def fail(*args, **kwargs):
        raise OSError(errno.ENOSPC, "synthetic persistence failure")

    with monkeypatch.context() as patch:
        patch.setattr(archive, "_sqlite_verify", fail)
        with pytest.raises(OSError) as error:
            verify(workspace, identifier, restore_into="new")
        assert error.value.errno == errno.ENOSPC
    assert not (workspace / "isolated-new").exists()
    assert sentinel.read_bytes() == b"sentinel"
    assert path.read_bytes() == before
    assert (
        verify(workspace, identifier, restore_into="new")["state"]
        == State.RESTORE_TESTED
    )


def test_archive_cli_pins_manifest_and_separates_export(store, monkeypatch, capsys):
    source, workspace, path = store
    declaration = _spec([("data/test.sqlite", "sqlite", "data")])
    monkeypatch.setattr(
        sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(declaration).encode()))
    )
    common = ["--workspace", str(workspace)]
    assert main(["data", "archive-capture", *common, "--source", f"data={source}"]) == 0
    identifier = json.loads(capsys.readouterr().out)["manifest_id"]
    assert (
        main(["data", "archive-restore", *common, "--id", identifier, "--into", "cli"])
        == 0
    )
    assert json.loads(capsys.readouterr().out)["state"] == "restore_tested"
    assert (
        main(
            [
                "data",
                "archive-export",
                *common,
                "--root",
                str(source),
                "--db",
                path.name,
                "--revision",
                _REVISION,
            ]
        )
        == 0
    )
    exported = json.loads(capsys.readouterr().out)["manifest_id"]
    assert main(["data", "archive-verify", *common, "--id", exported]) == 0
    assert (
        main(["data", "archive-restore", *common, "--id", exported, "--into", "export"])
        == 1
    )
    assert not (workspace / "isolated-export").exists()


@pytest.mark.parametrize(
    "path",
    ["data/../external", "/external/x", "data//a", "data/file.sqlite-wal", "data/a\\b"],
)
def test_declaration_rejects_unsafe_paths(path):
    with pytest.raises(Unavailable, match="path_invalid"):
        Request.parse(_spec([(path, "opaque", "data")]))


def test_abrupt_exit_before_publish_can_be_retried(store):
    source, workspace, _ = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    identifier = capture(workspace, {"data": source}, request, encoding="plain")[
        "manifest_id"
    ]
    code = (
        "import os, sys\n"
        "from pathlib import Path\n"
        "from argos.backend.core.lifecycle import archive\n"
        "original = archive._decode\n"
        "def interrupt(*args):\n"
        "    original(*args)\n"
        "    os._exit(79)\n"
        "archive._decode = interrupt\n"
        "archive.verify(Path(sys.argv[1]), sys.argv[2], restore_into='after-crash')\n"
    )
    import subprocess

    result = subprocess.run(
        [sys.executable, "-B", "-c", code, str(workspace), identifier],
        timeout=20,
        check=False,
        capture_output=True,
    )
    assert result.returncode == 79
    assert list(workspace.glob(".stage-*/data/test.sqlite"))
    assert not (workspace / "isolated-after-crash").exists()
    assert (
        verify(workspace, identifier, restore_into="after-crash")["state"]
        == State.RESTORE_TESTED
    )


@pytest.mark.parametrize(
    "boundary", ["before_publish", "after_publish", "before_receipt", "after_receipt"]
)
@pytest.mark.parametrize("operation", ["capture", "restore"])
def test_reconcile_real_process_exit_at_publication(store, boundary, operation):
    import subprocess

    source, workspace, path = store
    data = _spec([("data/test.sqlite", "sqlite", "data")])
    request = Request.parse(data)
    if operation == "restore":
        identifier = capture(workspace, {"data": source}, request, encoding="plain")[
            "manifest_id"
        ]
    else:
        identifier = ""
    script = """
import json, os, sys
from pathlib import Path
from argos.backend.core.lifecycle import archive
workspace, source, declaration, operation, boundary, identifier = sys.argv[1:]
rename = archive._rename
def crash(root, old, new, fd):
    target = old.startswith(".receipt-") if boundary.endswith("_receipt") else (
        new.startswith(("package-", "isolated-"))
    )
    if not target:
        return rename(root, old, new, fd)
    if boundary.startswith("after_"):
        rename(root, old, new, fd)
    os._exit(74)
archive._rename = crash
if operation == "capture":
    request = archive.Request.parse(json.loads(declaration))
    archive.capture(Path(workspace), {"data": Path(source)}, request, encoding="plain")
else:
    archive.verify(Path(workspace), identifier, restore_into="crashed")
"""
    original = path.read_bytes()
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            script,
            str(workspace),
            str(source),
            json.dumps(data),
            operation,
            boundary,
            identifier,
        ],
        timeout=20,
        check=False,
        capture_output=True,
    )
    assert result.returncode == 74
    if operation == "capture":
        published = list(workspace.glob("package-*"))
        if boundary == "before_publish":
            assert not published
            assert (
                capture(workspace, {"data": source}, request, encoding="plain")["state"]
                == State.CREATED
            )
        else:
            assert len(published) == 1
            identifier = published[0].name.removeprefix("package-")
            catalog = workspace / "catalog" / identifier
            assert bool(list(catalog.glob("*.json"))) == (boundary == "after_receipt")
            receipt = archive.reconcile(workspace, identifier)
            assert receipt["state"] == State.VERIFIED
            assert archive.reconcile(workspace, identifier) == receipt
    elif boundary == "before_publish":
        assert not (workspace / "isolated-crashed").exists()
        assert (
            verify(workspace, identifier, restore_into="crashed")["state"]
            == State.RESTORE_TESTED
        )
    else:
        restored = workspace / "isolated-crashed" / "data" / path.name
        info = restored.stat()
        receipt = archive.reconcile(workspace, identifier, restore_into="crashed")
        assert receipt["state"] == State.RESTORE_TESTED
        assert (
            archive.reconcile(workspace, identifier, restore_into="crashed") == receipt
        )
        assert restored.stat().st_ino == info.st_ino
        assert restored.read_bytes() == original
    assert path.read_bytes() == original


@pytest.mark.parametrize("boundary", ["before_receipt_rename", "after_receipt_rename"])
def test_reconcile_after_receipt_interruption(store, boundary, monkeypatch):
    source, workspace, _ = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    identifier = capture(workspace, {"data": source}, request, encoding="plain")[
        "manifest_id"
    ]
    original = archive._rename

    def fail(root, old, new, fd):
        if old.startswith(".receipt-"):
            if boundary == "after_receipt_rename":
                original(root, old, new, fd)
            raise OSError(errno.ENOSPC, "receipt persistence")
        original(root, old, new, fd)

    with monkeypatch.context() as patch:
        patch.setattr(archive, "_rename", fail)
        with pytest.raises(OSError):
            verify(workspace, identifier, restore_into="once")
    assert (workspace / "isolated-once").exists()
    receipt = archive.reconcile(workspace, identifier, restore_into="once")
    assert archive.reconcile(workspace, identifier, restore_into="once") == receipt
    folder = workspace / "catalog" / identifier
    entries = [json.loads(path.read_bytes()) for path in folder.glob("*.json")]
    assert entries.count(receipt) == 1


def test_concurrent_reconciliation_and_corrupt_restoration(store):
    from concurrent.futures import ThreadPoolExecutor

    source, workspace, _ = store
    request = Request.parse(_spec([("data/test.sqlite", "sqlite", "data")]))
    identifier = capture(workspace, {"data": source}, request, encoding="gzip")[
        "manifest_id"
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(
            pool.map(lambda _: archive.reconcile(workspace, identifier), range(8))
        )
    assert all(status == statuses[0] for status in statuses)

    def competing_restore(_):
        try:
            return verify(workspace, identifier, restore_into="modified")["state"]
        except FileExistsError:
            return "collision"

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert set(pool.map(competing_restore, range(2))) == {
            State.RESTORE_TESTED,
            "collision",
        }
    path = workspace / "isolated-modified/data/test.sqlite"
    path.chmod(0o600)
    path.write_bytes(b"x" * path.stat().st_size)
    path.chmod(0o400)
    with pytest.raises(Unavailable, match="restored_fingerprint"):
        archive.reconcile(workspace, identifier, restore_into="modified")
