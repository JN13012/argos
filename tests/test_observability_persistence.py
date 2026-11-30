"""Local qualification of transactional facts and supervision measurements."""

import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from argos.backend.attack.recon.observability import RECON
from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.observability import WEB
from argos.backend.attack.web.receipts import (
    WebIntegrityError,
    WebPersistenceError,
    canonical,
    digest,
)
from argos.backend.attack.web.runtime import WebRuntime
from argos.backend.attack.web.store import WebStore
from argos.backend.core.observability.journal import (
    ArchiveGrant,
    ArchiveIntegrityError,
    iter_pages,
)
from argos.backend.core.observability.metrics import RunMetrics
from argos.backend.core.observability.reporting import page_view

from test_web_runtime import request
from test_web_runtime import setup as setup


def project(path, mission, stream):
    path.chmod(0o600)
    grant = ArchiveGrant(path.parent, Path(path.name), uuid4(), frozenset({mission}))
    return tuple(iter_pages(grant, mission, (stream,)))


def test_refusals_keep_legacy_boundary_and_1400_new_facts_per_mission_view(tmp_path):
    database = tmp_path / "refusals.sqlite"
    first, second = uuid4(), uuid4()
    with WebStore(database) as store:
        with store.db:
            store.db.execute(
                "CREATE TABLE web_http_denials(sequence INTEGER PRIMARY KEY "
                "AUTOINCREMENT, request_id TEXT, mission_id TEXT, code TEXT, "
                "recorded_at TEXT)"
            )
            store.db.execute(
                "INSERT INTO web_http_denials VALUES(1201,?,?,?,?)",
                (str(uuid4()), str(first), "scope_denied", "2026-01-01T00:00:00+00:00"),
            )
        store.initialize()
        for index in range(1400):
            store.deny(
                request(first if index % 2 else second, "/canary-hidden"),
                "scope_denied",
            )
        store.initialize()
    original = database.read_bytes()
    for mission, count in ((first, 701), (second, 700)):
        pages = project(database, mission, WEB)
        events = [event for page in pages for event in page.events]
        assert len(events) == len({event.event_id for event in events}) == count
        assert all(event.extension is not None for event in events)
        assert (
            sum(
                1
                for event in events
                if event.extension is not None
                and dict(event.extension.data)["post_retention"] is True
            )
            == 700
        )
        assert {event.source.scope.mission_id for event in events} == {mission}
        assert "web.denials_historical_window" in pages[0].gaps
        assert "canary-hidden" not in json.dumps([page_view(page) for page in pages])
    assert database.read_bytes() == original


def test_sqlite_full_leaves_committed_refusals_visible(tmp_path):
    database = tmp_path / "full.sqlite"
    missions = [uuid4(), uuid4()]
    committed = set()
    with WebStore(database) as store:
        store.db.execute("PRAGMA page_size=1024")
        store.initialize()
        pages = store.db.execute("PRAGMA page_count").fetchone()[0]
        store.db.execute(f"PRAGMA max_page_count={pages + 3}")
        with pytest.raises(sqlite3.OperationalError) as failure:
            for index in range(1000):
                item = request(missions[index % 2], "/canary")
                store.deny(item, "scope_denied")
                committed.add(str(item.request_id))
        assert failure.value.sqlite_errorcode == sqlite3.SQLITE_FULL
        assert len(committed) > 1
    with WebStore(database, readonly=True) as store:
        assert {
            row[0]
            for row in store.db.execute("SELECT request_id FROM web_http_denials")
        } == committed


def test_recon_recovery_of_legacy_state_records_only_new_revision(tmp_path):
    database = tmp_path / "legacy.sqlite"
    mission, rid = uuid4(), uuid4()
    legacy = dict(
        id=str(rid),
        mission_id=str(mission),
        status="running",
        reason="canary-recon-private",
        stages=[dict(tool="html", state="running")],
    )
    with sqlite3.connect(database) as db:
        db.execute(
            "CREATE TABLE recon_runs(id TEXT PRIMARY KEY, payload TEXT, sha256 TEXT)"
        )
        db.execute(
            "INSERT INTO recon_runs VALUES(?,?,?)",
            (str(rid), canonical(legacy), digest(legacy)),
        )
    assert project(database, mission, RECON)[0].events == ()
    with ReconStore(database) as store:
        assert store.get(rid) == legacy
        store.reconcile()
        store.reconcile()
        assert store.get(rid)["status"] == "interrupted"
        ((_, revision),) = store.revisions(mission)
        assert revision["legacy_anchor"]
        assert revision["previous_snapshot_sha256"] == digest(legacy)
        assert revision["metrics"] is None
    (page,) = project(database, mission, RECON)
    assert {event.state for event in page.events} == {"interrupted"}
    assert {event.reason_code for event in page.events} == {"runtime_lost"}
    assert "canary-recon-private" not in json.dumps(page_view(page))


def test_recon_snapshot_revision_and_head_rollback_together(tmp_path):
    database = tmp_path / "recon.sqlite"
    sqlite3.connect(database).close()
    mission, other, rid, job = (uuid4() for _ in range(4))
    value = dict(
        id=str(rid),
        mission_id=str(mission),
        status="running",
        stages=[dict(tool="nmap", state="running", job_id=str(job))],
    )
    with ReconStore(database) as store:
        store.initialize()
        store.save(value)
        store.save(value)
        assert not list(store.revisions(other))
        terminal = dict(
            value,
            status="partial",
            reason="canary-recon-reason",
            observations="canary-large-body" * 1000,
        )
        with pytest.raises(WebIntegrityError, match="mission"):
            store.save(dict(terminal, mission_id=str(other)))
        with store.db:
            store.db.execute(
                "CREATE TRIGGER fail_head BEFORE INSERT ON recon_revision_heads "
                "BEGIN SELECT RAISE(ABORT,'synthetic write failure'); END"
            )
        with pytest.raises(sqlite3.IntegrityError):
            store.save(terminal, metrics=RunMetrics(1000))
        assert store.get(rid) == value
        assert len(list(store.revisions(mission))) == 1
        with store.db:
            store.db.execute("DROP TRIGGER fail_head")
        store.save(terminal, metrics=RunMetrics(1000))
        assert store.get(rid) == terminal
        (_, first), (_, second) = store.revisions(mission)
        assert first["changes"][1]["job_id"] == str(job)
        assert second["changes"] == [
            dict(
                index=None,
                state="partial",
                component="recon_run",
                reason="reason_unavailable",
            )
        ]
        assert len(canonical(second)) < 1000
    (page,) = project(database, mission, RECON)
    assert len(page.events) == 4
    measured = next(event for event in page.events if event.measurements)
    assert measured.state == "partial"
    assert measured.measurements[0].reading.value == 1000
    assert measured.measurements[1].reading.value is None
    assert "canary-" not in json.dumps(page_view(page))
    assert project(database, other, RECON)[0].events == ()
    with ReconStore(database) as store, store.db:
        store.db.execute("DELETE FROM recon_revisions WHERE revision=2")
    with pytest.raises(ArchiveIntegrityError):
        project(database, mission, RECON)


def test_sqlite_full_preserves_recon_snapshot_and_history(tmp_path):
    database = tmp_path / "full.sqlite"
    sqlite3.connect(database).close()
    mission, rid = uuid4(), uuid4()
    active = dict(id=str(rid), mission_id=str(mission), status="running", stages=[])
    with ReconStore(database) as store:
        store.initialize()
        store.save(active)
        original = tuple(store.revisions(mission))
        pages = store.db.execute("PRAGMA page_count").fetchone()[0]
        store.db.execute(f"PRAGMA max_page_count={pages}")
        with pytest.raises(sqlite3.OperationalError) as failure:
            store.save(dict(active, status="partial", data="x" * 1_000_000))
        assert failure.value.sqlite_errorcode == sqlite3.SQLITE_FULL
    with ReconStore(database, readonly=True) as store:
        assert store.get(rid) == active
        assert tuple(store.revisions(mission)) == original


def test_process_loss_during_recon_commit_keeps_previous_checkpoint(tmp_path):
    database = tmp_path / "crash.sqlite"
    sqlite3.connect(database).close()
    mission, rid = uuid4(), uuid4()
    active = dict(id=str(rid), mission_id=str(mission), status="running", stages=[])
    with ReconStore(database) as store:
        store.initialize()
        store.save(active)
        original = tuple(store.revisions(mission))
        with store.db:
            store.db.execute(
                "CREATE TRIGGER interrupt_commit BEFORE INSERT ON recon_revision_heads "
                "BEGIN SELECT synthetic_exit(); END"
            )
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import os, sys\n"
            "from uuid import UUID\n"
            "from argos.backend.attack.recon.store import ReconStore\n"
            "with ReconStore(sys.argv[1]) as store:\n"
            "    store.db.create_function('synthetic_exit', 0, lambda: os._exit(74))\n"
            "    store.save(dict(store.get(UUID(sys.argv[2])), status='completed'))\n",
            str(database),
            str(rid),
        ],
        check=False,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode == 74 and not result.stderr
    # A writable SQLite open can recover the abandoned rollback journal.
    with ReconStore(database) as store:
        assert store.get(rid) == active
        assert tuple(store.revisions(mission)) == original
        with store.db:
            store.db.execute("DROP TRIGGER interrupt_commit")
        store.reconcile()
        store.reconcile()
        assert store.get(rid)["status"] == "interrupted"
        assert len(tuple(store.revisions(mission))) == 2


def test_web_failed_measurement_write_rolls_back_terminal_and_recovery_does_not_replay(
    setup,
):
    runtime, mission, worker, resolver, verifier = setup()
    with runtime:
        rid = runtime.submit(request(mission))
        with WebStore(runtime.database) as store, store.db:
            store.db.execute(
                "CREATE TRIGGER fail_metric BEFORE INSERT ON web_http_measurements "
                "BEGIN SELECT RAISE(ABORT,'synthetic persistence failure'); END"
            )
        with pytest.raises(WebPersistenceError):
            runtime.run(rid)
        with WebStore(runtime.database) as store:
            assert (
                store.evidence(rid) is None and store.snapshot(rid).state == "running"
            )
            assert (
                store.db.execute(
                    "SELECT count(*) FROM web_http_measurements"
                ).fetchone()[0]
                == 0
            )
            with store.db:
                store.db.execute("DROP TRIGGER fail_metric")
    assert len(worker.calls) == 1
    with WebRuntime(
        runtime.database, verifier, worker=worker, resolver=resolver
    ) as recovered:
        assert recovered.get(rid).state == "interrupted"
    assert len(worker.calls) == 1
    (page,) = project(runtime.database, mission, WEB)
    assert page.events[-1].state == "interrupted"
    assert page.events[-1].measurements == ()


def test_web_metrics_are_bound_to_verified_receipt_and_scope(setup):
    runtime, mission, worker, _, _ = setup()
    with runtime:
        rid = runtime.submit(request(mission))
        done = runtime.run(rid)
        assert done.state == "completed"
        worker.callback = lambda active, cancel: cancel.set()
        cancelled = runtime.run(runtime.submit(request(mission, "/cancelled")))
        assert cancelled.state == "cancelled"
        assert len(worker.calls) == 2
    (page,) = project(runtime.database, mission, WEB)
    measured = next(
        event
        for event in page.events
        if event.measurements and event.state == "completed"
    )
    assert measured.state == "completed"
    duration = measured.measurements[0].reading.value
    assert duration is not None and duration > 0
    tree = [m for m in measured.measurements if m.scope == "process_tree"]
    assert tree and all(m.reading.value is None for m in tree)
    incomplete = next(event for event in page.events if event.state == "cancelled")
    volume = next(m for m in incomplete.measurements if m.name == "received_body")
    assert volume.reading.value is None
    assert "canary-" not in json.dumps(page_view(page))
    other = uuid4()
    with ReconStore(runtime.database) as store:
        store.initialize()
        for owner in (mission, other):
            store.save(
                dict(
                    id=str(uuid4()),
                    mission_id=str(owner),
                    status="partial",
                    stages=[
                        dict(
                            tool="html",
                            state="partial",
                            requests=[
                                dict(
                                    request_id=str(rid),
                                    state="completed",
                                    evidence_sha256=done.evidence_sha256,
                                ),
                            ],
                        )
                    ],
                )
            )
    for owner, expected in ((mission, rid), (other, None)):
        (page,) = project(runtime.database, owner, RECON)
        refs = [
            ref
            for event in page.events
            for _, ref in event.references
            if ref.kind in {"web.request", "web.receipt"}
        ]
        assert len(refs) == 2 and all(ref.key == expected for ref in refs)
    with WebStore(runtime.database) as store, store.db:
        store.db.execute(
            "UPDATE web_http_measurements SET mission_id=? WHERE request_id=?",
            (str(uuid4()), str(rid)),
        )
    with pytest.raises(ArchiveIntegrityError):
        project(runtime.database, mission, WEB)


def test_process_sampling_qualifies_clocks_scope_and_unavailable_volumes():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from argos.backend.core.observability.metrics import SupervisionSpan\n"
            "from dataclasses import asdict\n"
            "import json, time\n"
            "span = SupervisionSpan(observes_wait=True)\n"
            "span.wait(time.sleep, .05)\n"
            "data = bytearray(8 * 1024 * 1024)\n"
            "sum(i*i for i in range(1_000_000))\n"
            "print(json.dumps(asdict(span.sample())))\n",
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    sample = RunMetrics.from_dict(json.loads(result.stdout))
    assert sample.wait_ns is not None
    assert sample.duration_ns >= sample.wait_ns >= 50_000_000
    assert sample.received_bytes is None
    if sys.platform == "linux":
        assert sample.user_us is not None and sample.user_us > 0
        assert sample.system_us is not None and sample.system_us >= 0
        assert sample.peak_rss_bytes is not None
        assert sample.peak_rss_bytes >= 8 * 1024 * 1024


def test_recon_cache_revalidates_after_another_writer_and_rollback(tmp_path):
    path = tmp_path / "recon.sqlite"
    sqlite3.connect(path).close()
    mission, run = uuid4(), uuid4()
    value = dict(id=str(run), mission_id=str(mission), status="running", stages=[])
    with ReconStore(path) as first, ReconStore(path) as second:
        first.initialize()
        first.save(value)
        second.save(dict(value, status="partial"))
        first.save(value)
        assert [entry["run_state"] for _, entry in first.revisions(mission)] == [
            "running",
            "partial",
            "running",
        ]
        with second.db:
            second.db.execute(
                "CREATE TRIGGER reject_facts BEFORE INSERT ON recon_revisions "
                "BEGIN SELECT RAISE(ABORT,'synthetic failure'); END"
            )
        with pytest.raises(sqlite3.IntegrityError):
            first.save(dict(value, status="completed"))
        with second.db:
            second.db.execute("DROP TRIGGER reject_facts")
        first.save(dict(value, status="completed"))
        assert len(list(first.revisions(mission))) == 4
        with second.db:
            second.db.execute(
                "UPDATE recon_runs SET payload=payload || ' ',sha256=? WHERE id=?",
                ("f" * 64, str(run)),
            )
        with pytest.raises(WebIntegrityError, match="snapshot differs"):
            first.save(value)
