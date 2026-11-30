import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from argos.backend.core.lifecycle import inventory
from argos.backend.core.lifecycle.inventory import Unavailable, inspect
from argos.backend.lifecycle import read_file, read_inventory

_MISSION = UUID("3efec7e6-443e-45b7-8186-e25e50c6890b")
_OTHER = UUID("517c7071-5fd5-4654-8dd2-cf460683ec33")
_SECRET = "private-test-canary-8bb6f1"


def _root(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    return root


def _database(path, *, add_other=True):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TABLE pentest_missions(id TEXT PRIMARY KEY,state TEXT,title TEXT)"
        )
        db.execute(
            "INSERT INTO pentest_missions VALUES(?, 'completed', ?)",
            (str(_MISSION), _SECRET),
        )
        if add_other:
            db.execute(
                "INSERT INTO pentest_missions VALUES(?, 'active', ?)",
                (str(_OTHER), _SECRET),
            )
    path.chmod(0o600)
    return path


def _snapshot(root, **kwargs):
    return inspect(root, read_inventory, file_reader=read_file, **kwargs)


def test_scoped_projection_is_stable_after_other_mission_update(tmp_path):
    root = _root(tmp_path)
    path = _database(root / f"{_SECRET}.sqlite")
    selected = (Path(path.name),)
    before = _snapshot(root, selected=selected, mission=_MISSION).document()
    assert {e["mission_id"] for e in before["entries"]} == {str(_MISSION)}
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "UPDATE pentest_missions SET state='draft', title='modified' WHERE id=?",
            (str(_OTHER),),
        )
    assert _snapshot(root, selected=selected, mission=_MISSION).document() == before
    assert _SECRET not in json.dumps(_snapshot(root).document())
    assert str(_OTHER) not in json.dumps(before)


def test_no_source_change_or_sqlite_auxiliary_creation(tmp_path):
    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")
    os.utime(path, ns=(1, path.stat().st_mtime_ns))
    before_bytes = path.read_bytes()
    os.utime(path, ns=(1, path.stat().st_mtime_ns))
    before = path.stat()
    assert _snapshot(root).document() == _snapshot(root).document()
    after = path.stat()
    assert (before.st_atime_ns, before.st_mtime_ns, before.st_ctime_ns) == (
        after.st_atime_ns,
        after.st_mtime_ns,
        after.st_ctime_ns,
    )
    assert path.read_bytes() == before_bytes
    assert sorted(root.iterdir()) == [path]


def test_active_sqlite_writer_and_auxiliaries_are_never_read(tmp_path):
    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")

    def unread(*args):
        pytest.fail("reader opened an active file")

    with closing(sqlite3.connect(path)) as writer:
        writer.execute("BEGIN IMMEDIATE")
        snapshot = inspect(root, unread, selected=(Path(path.name),))
        assert snapshot.entries[0].verification == "sqlite_active"
        writer.execute("UPDATE pentest_missions SET state='draft'")
        snapshot = inspect(root, unread, selected=(Path(path.name),))
        assert {e.verification for e in snapshot.entries if e.kind == "store"} == {
            "sqlite_auxiliaries_present"
        }
        assert any(e.kind == "sqlite_auxiliary" for e in snapshot.entries)
        writer.rollback()
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        writer.execute("UPDATE pentest_missions SET state='draft'")
        writer.commit()
        snapshot = inspect(root, unread, selected=(Path(path.name),))
        assert len([e for e in snapshot.entries if e.kind == "sqlite_auxiliary"]) == 2
    snapshot = inspect(root, unread, selected=(Path(path.name),))
    assert snapshot.entries[0].verification == "sqlite_journal_mode_unverified"


def test_rejects_links_alternate_uids_and_path_escape(tmp_path, monkeypatch):
    root = _root(tmp_path)
    outside = _database(tmp_path / "outside.sqlite")
    linked = root / "linked.sqlite"
    linked.symlink_to(outside)
    os.link(outside, root / "hard.sqlite")
    other_uid = root / "memory" / f"uid-{os.geteuid() + 1}"
    other_uid.mkdir(parents=True, mode=0o700)
    _database(other_uid / f"{_MISSION}.sqlite")
    link = root / "elsewhere"
    link.symlink_to(tmp_path, target_is_directory=True)

    def unread(*args):
        pytest.fail("reader followed an excluded path")

    snapshot = inspect(root, unread)
    assert {e.verification for e in snapshot.entries} == {"unsafe_file", "symlink"}
    for unsafe in (Path("../outside.sqlite"), outside):
        with pytest.raises(Unavailable, match="invalid_relative_path"):
            inspect(root, unread, selected=(unsafe,))
    with pytest.raises(OSError):
        inspect(link, unread)
    with monkeypatch.context() as patch:
        original = inventory._info

        def fake_owner(fd, name):
            info = original(fd, name)
            if info is not None and name == "foreign.sqlite":
                fields = list(info)
                fields[4] += 1
                return os.stat_result(fields)
            return info

        _database(root / "foreign.sqlite")
        patch.setattr(inventory, "_info", fake_owner)
        assert "foreign_owner_excluded" in inspect(root, unread).issues


def test_rename_parent_after_lstat_is_rejected(tmp_path, monkeypatch):
    root = _root(tmp_path)
    parent = root / "missions"
    parent.mkdir(mode=0o700)
    _database(parent / "missions.sqlite3")
    original = inventory._open_at

    def substitute(fd, path, flags, **kwargs):
        if path == Path("missions/missions.sqlite3") and parent.is_dir():
            parent.rename(tmp_path / "moved")
            parent.symlink_to(tmp_path / "moved", target_is_directory=True)
        return original(fd, path, flags, **kwargs)

    monkeypatch.setattr(inventory, "_open_at", substitute)
    with pytest.raises(Unavailable, match="source_tree_unstable"):
        _snapshot(root)


def test_pre_c2_risks_and_recon_divergence_are_explicit(tmp_path):
    from argos.backend.attack.recon.store import ReconStore
    from argos.backend.attack.web.receipts import canonical, digest

    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")
    run = {"id": str(uuid4()), "mission_id": str(_MISSION), "status": "running"}
    legacy = {**run, "id": str(uuid4()), "status": "interrupted", "reason": _SECRET}
    with ReconStore(path) as recon:
        recon.initialize()
        recon.save(run)
        with recon.db:
            recon.db.execute(
                "INSERT INTO recon_runs VALUES(?,?,?)",
                (legacy["id"], canonical(legacy), digest(legacy)),
            )
            recon.db.execute("CREATE TABLE web_http_version(version INTEGER)")
            recon.db.execute("INSERT INTO web_http_version VALUES(1)")
            recon.db.execute(
                "CREATE TABLE web_http_requests(id TEXT,mission_id TEXT,state TEXT)"
            )
            recon.db.execute(
                "INSERT INTO web_http_requests VALUES(?,?,?)",
                (str(uuid4()), str(_MISSION), "completed"),
            )
    snapshot = _snapshot(root)
    store = next(e for e in snapshot.entries if e.kind == "store")
    reasons = store.compatibility.reasons
    assert set(reasons) >= {
        "http_pre_c2_global_refusal_truncation",
        "http_pre_c2_terminal_without_measurement",
        "http_terminal_measurement_missing",
        "recon_pre_c2_snapshot_without_revision",
        "recon_pre_c2_run_without_head",
    }
    assert store.compatibility.write == "blocked"
    assert store.compatibility.writer is None
    assert store.compatibility.history == "unknown"
    old = next(
        e for e in snapshot.entries if e.owner == "recon" and e.state == "interrupted"
    )
    assert old.historical and "recon_head_unavailable" in old.compatibility.reasons
    with closing(sqlite3.connect(path)) as db, db:
        changed = {**run, "status": "completed"}
        db.execute(
            "UPDATE recon_runs SET payload=?,sha256=? WHERE id=?",
            (canonical(changed), digest(changed), run["id"]),
        )
    snapshot = _snapshot(root)
    assert any(
        e.owner == "recon" and e.compatibility.read == "inconsistent"
        for e in snapshot.entries
    )
    assert _SECRET not in json.dumps(snapshot.document())


def test_report_scope_and_backup_manifest_never_follow_recorded_paths(tmp_path):
    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")
    report = root / f"{_SECRET}.json"
    report.write_text(
        json.dumps(
            dict(
                schema_version=1,
                mission_id=str(_MISSION),
                run_id=str(uuid4()),
                configuration_sha256="a" * 64,
                receipts=[
                    {"request_id": str(uuid4()), "sha256": "b" * 64, "secret": _SECRET}
                ],
            )
        ),
        encoding="utf-8",
    )
    snapshot = _snapshot(
        root,
        mission=_MISSION,
        selected=(Path(path.name),),
        artifacts=(Path(report.name),),
    )
    item = next(e for e in snapshot.entries if e.kind == "report")
    assert item.version == "w6_receipts_v1"
    assert any(
        link.source == item.id
        and link.kind == "report_receipt"
        and link.resolution == "unresolved"
        for link in snapshot.dependencies
    )
    assert _SECRET not in json.dumps(snapshot.document())
    scoped = _snapshot(
        root,
        mission=_OTHER,
        selected=(Path(path.name),),
        artifacts=(Path(report.name),),
    )
    assert {e.kind for e in scoped.entries} == {"mission"}
    backup = root / "backups"
    backup.mkdir(mode=0o700)
    (backup / "before.json").write_text(
        json.dumps({"../../outside": {".": {"sha256": "a" * 64, "secret": _SECRET}}}),
        encoding="utf-8",
    )
    snapshot = _snapshot(root)
    item = next(e for e in snapshot.entries if e.kind == "backup")
    assert item.verification == "file_metadata_unavailable"
    assert _SECRET not in json.dumps(snapshot.document())


def test_memory_requires_attested_uid_and_mission(tmp_path):
    from argos.backend.attack.review.memory import MemoryEngine

    root = _root(tmp_path)
    main_db = _database(root / "missions.sqlite3")
    engine = MemoryEngine(root / "memory", _MISSION)
    with closing(engine._connect(create=True)):
        pass
    options = dict(
        mission=_MISSION, selected=(Path(main_db.name),), memory_default=True
    )
    result = _snapshot(root, **options)
    assert any(
        e.kind == "memory" and e.verification == "verified" for e in result.entries
    )
    with closing(sqlite3.connect(engine.path)) as db, db:
        db.execute(
            "UPDATE memory_head SET uid=?,mission_id=?", (engine.uid + 1, str(_OTHER))
        )
    result = _snapshot(root, **options)
    assert all(e.kind != "memory" for e in result.entries)
    assert str(_OTHER) not in json.dumps(result.document())
    assert any(
        "memory_reader_inconsistent" in e.compatibility.reasons for e in result.entries
    )


def test_mission_activity_uses_only_bound_owner_facts(tmp_path):
    from argos.backend.attack.web.store import WebStore

    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")
    with WebStore(path) as store:
        store.initialize()
        with store.db:
            store.db.executemany(
                "INSERT INTO web_http_denials(request_id,mission_id,code,recorded_at) "
                "VALUES(?,?,?,?)",
                [
                    (
                        str(uuid4()),
                        str(_MISSION),
                        "scope_denied",
                        "2026-10-01T12:00:00+00:00",
                    ),
                    (
                        str(uuid4()),
                        str(_OTHER),
                        "scope_denied",
                        "2026-11-01T12:00:00+00:00",
                    ),
                ],
            )
    snapshot = _snapshot(root, mission=_MISSION, selected=(Path(path.name),))
    mission = next(e for e in snapshot.entries if e.kind == "mission")
    assert mission.last_activity == "2026-10-01T12:00:00+00:00"
