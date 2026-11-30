"""Offline comparison with the pre-C.2 persistence classes on synthetic copies."""

import argparse
import ctypes
import errno
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from uuid import UUID, uuid4

from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.config import WebMissionConfig
from argos.backend.attack.web.contracts import WebRequest
from argos.backend.attack.web.receipts import WebIntegrityError, digest, receipt
from argos.backend.attack.web.store import WebStore
from argos.backend.core.mission_store import MissionStore
from argos.backend.core.missions import Mission

_LEGACY_SHA = "e0c9b99"


class _Rule(ctypes.Structure):
    _pack_ = 1
    _layout_ = "ms"
    _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]


def _write_boundary(directory: Path | None) -> int:
    """Restrict writes of this fresh child with Linux Landlock."""
    libc = ctypes.CDLL(None, use_errno=True)

    def system_call(number, *args):
        result = libc.syscall(number, *args)
        if result < 0:
            raise OSError(ctypes.get_errno(), "Landlock qualification unavailable")
        return result

    abi = system_call(444, None, 0, 1)
    mask = sum(1 << right for right in (1, *range(4, 13)))
    if abi >= 2:
        mask |= 1 << 13  # Cross-directory rename and link.
    if abi >= 3:
        mask |= 1 << 14  # Truncate.
    handled = ctypes.c_uint64(mask)
    ruleset = system_call(444, ctypes.byref(handled), ctypes.sizeof(handled), 0)
    try:
        if directory is not None:
            anchor = os.open(directory, os.O_PATH | os.O_DIRECTORY | os.O_CLOEXEC)
            try:
                rule = _Rule(mask, anchor)
                system_call(445, ruleset, 1, ctypes.byref(rule), 0)
            finally:
                os.close(anchor)
        if libc.prctl(38, 1, 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "no_new_privs unavailable")
        system_call(446, ruleset, 0)
    finally:
        os.close(ruleset)
    return abi


def _child():
    target, case, payload, guard = sys.argv[2:]
    # The file is loaded directly and imports at the top run the parent
    # checkout. The launcher prepends the legacy tree before loading this file.
    database = Path(target)
    facts = json.loads(payload)
    abi = _write_boundary(None if guard == "yes" else database.parent)
    if guard == "yes":
        try:
            descriptor = os.open(database, os.O_RDWR)
        except OSError as error:
            if error.errno not in (errno.EACCES, errno.EPERM, errno.EROFS):
                raise
        else:
            os.close(descriptor)
            raise AssertionError("Landlock allowed a writable descriptor")

    try:
        if case == "refusal":
            with WebStore(database) as store:
                store.deny(
                    WebRequest(UUID(facts["mission"]), "http://synthetic.invalid/"),
                    "scope_denied",
                )
        elif case == "terminal":
            with WebStore(database) as store:
                store.finish(
                    UUID(facts["request"]), UUID(facts["owner"]), facts["receipt"]
                )
        else:
            with ReconStore(database) as store:
                store.save(facts)
    except sqlite3.OperationalError as error:
        if guard == "yes" and (
            "readonly" in str(error).lower() or "unable to open" in str(error).lower()
        ):
            return {"blocked": True, "abi": abi}
        raise
    if guard == "yes":
        raise AssertionError("Legacy writer crossed the kernel boundary")
    return {"blocked": False, "abi": abi}


def _run_child(old: Path, database: Path, case: str, facts: dict, *, guarded: bool):
    module = Path(__file__).absolute()
    command = (
        "import runpy,sys;"
        "sys.path.insert(0, sys.argv[1]);"
        "entry=sys.argv.pop(2);sys.argv[1]='--child';"
        "runpy.run_path(entry,run_name='__main__')"
    )
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        command,
        str(old),
        str(module),
        str(database),
        case,
        json.dumps(facts),
        "yes" if guarded else "no",
    ]
    return argv


def _read_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _compat(path: Path):
    from argos.backend.attack.web.lifecycle import compatibility

    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        names = {row[0] for row in db.execute("SELECT name FROM sqlite_schema")}
        return compatibility(db, names, None)


def _seed_terminal(path: Path) -> dict:
    from argos.backend.core.observability.metrics import RunMetrics

    configuration = WebMissionConfig.from_dict(
        {
            "schema_version": 2,
            "name": "Persistence fixture",
            "seeds": ["http://synthetic.invalid/"],
            "capabilities": ["http.discover"],
            "destination": {"kind": "evaluation_private", "networks": ["127.0.0.1/32"]},
        }
    )
    mission = Mission.draft(
        configuration.name, "synthetic", datetime.now(UTC) + timedelta(hours=1)
    )
    with MissionStore(path) as store:
        store.create(configuration.to_record(mission))
    owner = uuid4()
    configuration_sha = digest(json.loads(configuration.to_json()))
    with WebStore(path) as store:
        store.initialize()
        prepared = []
        for _ in range(2):
            request = WebRequest(mission.id, "http://synthetic.invalid/")
            item = receipt(
                request, configuration_sha, state="cancelled", error="cancelled"
            )
            store.create(
                SimpleNamespace(
                    request=request,
                    configuration_sha256=configuration_sha,
                    origin="http://synthetic.invalid",
                ),
                owner,
                max_pending=8,
            )
            prepared.append((request, item))
        control, sample = prepared[0]
        store.finish(control.request_id, owner, sample, metrics=RunMetrics(17))
    selected, terminal = prepared[1]
    return {
        "request": str(selected.request_id),
        "owner": str(owner),
        "receipt": terminal,
        "mission": str(mission.id),
    }


def run(old: Path, workspace: Path) -> dict:
    from argos.backend.attack.recon.lifecycle import RISKS

    # Only the fixture roots are passed to the legacy process, and only the
    # unguarded synthetic copy directory gets write permission.
    with TemporaryDirectory(dir=workspace, prefix="writer-") as temporary:
        base = Path(temporary)
        current = base / "current"
        writable = base / "copy"
        readonly = base / "guarded"
        for directory in (current, writable, readonly):
            directory.mkdir(mode=0o700)
        refusal, terminal, recon = (
            current / f"{name}.sqlite" for name in ("refusal", "terminal", "recon")
        )
        missions = [uuid4(), uuid4()]
        with WebStore(refusal) as store:
            store.initialize()
            for index in range(1002):
                store.deny(
                    WebRequest(missions[index % 2], "http://synthetic.invalid/"),
                    "scope_denied",
                )
        finished = _seed_terminal(terminal)
        sqlite3.connect(recon).close()
        run_id = uuid4()
        item = dict(
            id=str(run_id), mission_id=str(missions[0]), status="running", stages=[]
        )
        with ReconStore(recon) as store:
            store.initialize()
            store.save(item)
        cases = (
            ("refusal", refusal, {"mission": str(missions[0])}),
            (
                "terminal",
                terminal,
                {k: v for k, v in finished.items() if k != "mission"},
            ),
            ("recon_update", recon, {**item, "status": "completed"}),
            ("recon_new", recon, {**item, "id": str(uuid4())}),
        )
        before = {path: _read_digest(path) for path in (refusal, terminal, recon)}
        outcomes = {}
        for case, source, facts in cases:
            allowed = writable / f"{case}.sqlite"
            guarded = readonly / f"{case}.sqlite"
            for copy in (allowed, guarded):
                shutil.copyfile(source, copy)
                copy.chmod(0o600)
            guard_stamp = _read_digest(guarded)
            # An independently held SQLite reader coexists with the denied
            # legacy writer. The defensive barrier applies in the child.
            with closing(
                sqlite3.connect(guarded.as_uri() + "?mode=ro", uri=True)
            ) as reader:
                reader.execute("BEGIN")
                reader.execute("SELECT name FROM sqlite_schema LIMIT 1").fetchone()
                blocked = subprocess.check_output(
                    _run_child(old, guarded, case, facts, guarded=True),
                    cwd=old,
                    timeout=30,
                )
                assert json.loads(blocked)["blocked"]
            assert _read_digest(guarded) == guard_stamp
            assert not list(readonly.glob(f"{case}.sqlite-*"))
            result = subprocess.check_output(
                _run_child(old, allowed, case, facts, guarded=False),
                cwd=old,
                timeout=30,
            )
            assert not json.loads(result)["blocked"]
            outcomes[case] = {
                "guarded": True,
                "landlock_abi": json.loads(blocked)["abi"],
            }
            if case == "refusal":
                with closing(
                    sqlite3.connect(allowed.as_uri() + "?mode=ro", uri=True)
                ) as db:
                    counts = [
                        row[0]
                        for row in db.execute(
                            "SELECT count(*) FROM web_http_denials GROUP BY mission_id"
                        )
                    ]
                assert sum(counts) == 1000 and len(counts) == 2
                assert _compat(allowed).history == "unknown"
                outcomes[case].update(before=1002, after=sum(counts))
            elif case == "terminal":
                with WebStore(allowed, readonly=True) as store:
                    key = UUID(finished["request"])
                    assert store.evidence(key)
                    _, row = store.private_request(key)
                    assert row["state"] == "cancelled"
                    sample = store.archive_measurements(
                        key, UUID(finished["mission"]), row["evidence_sha256"]
                    )
                    assert (
                        sample is None
                        and "http_terminal_measurement_missing"
                        in _compat(allowed).reasons
                    )
                    outcomes[case].update(receipt=True, measurement=False)
            elif case == "recon_update":
                with ReconStore(allowed, readonly=True) as store:
                    assert store.get(run_id)["status"] == "completed"
                    try:
                        list(store.revisions(missions[0]))
                    except WebIntegrityError:
                        outcomes[case]["head_inconsistent"] = True
                    else:
                        raise AssertionError(
                            "Updated snapshot diverged without detection"
                        )
            else:
                with ReconStore(allowed, readonly=True) as store:
                    assert store.get(UUID(facts["id"]))
                    assert len(list(store.revisions(missions[0]))) == 1
                    assert (
                        store.db.execute(
                            "SELECT 1 FROM recon_revision_heads WHERE run_id=?",
                            (facts["id"],),
                        ).fetchone()
                        is None
                    )
                outcomes[case]["head_missing"] = RISKS[1]
        assert all(_read_digest(path) == sha for path, sha in before.items())
        return outcomes


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        print(json.dumps(_child()))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument(
            "--legacy-tree",
            type=Path,
            required=True,
            help=f"Isolated checkout of {_LEGACY_SHA}",
        )
        parser.add_argument("--workspace", type=Path, required=True)
        options = parser.parse_args()
        print(
            json.dumps(
                run(options.legacy_tree.resolve(), options.workspace.resolve()),
                indent=2,
                sort_keys=True,
            )
        )
