"""Offline qualification of the federation and its explicit archive boundary."""

import json
import os
import shutil
import sqlite3
from dataclasses import replace
from uuid import uuid4

import pytest
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.pentest.planner import ScanPlanner
from argos.backend.attack.web.observability import WEB
from argos.backend.attack.web.store import WebStore
from argos.backend.core.observability.contracts import (
    Availability,
    Extension,
    Measurement,
    Missing,
    Observed,
    Reference,
    Role,
    Scope,
    Unit,
)
from argos.backend.core.observability.journal import (
    ArchiveGrant,
    ArchiveIntegrityError,
    iter_pages,
    read_page,
)
from argos.backend.core.observability.reporting import page_view

from test_job_store import request as job_request
from test_job_store import running, terminal
from test_web_runtime import request
from test_web_runtime import setup as setup

STREAMS = (WEB, PENTEST)


@pytest.fixture
def archive(tmp_path, setup):
    runtime, mission, worker, resolver, _ = setup()
    with runtime:
        rid = runtime.submit(request(mission))
        assert runtime.run(rid).state == "completed"
    with WebStore(runtime.database) as web:
        web.deny(request(mission), "canary-denial-reason")
        http_events = web.events(rid)
        receipt = web.evidence(rid)
    assert receipt is not None
    pending = replace(job_request(), mission_id=mission)
    active = running(pending)
    done, native = terminal(active)
    with JobStore(runtime.database) as jobs:
        jobs.create(
            pending, replace(ScanPlanner().initial(), rationale="canary-rationale")
        )
        jobs.advance(active)
        jobs.advance(done, evidence=replace(native, arguments=("canary-argument",)))
        job_events = jobs.events_for_job(pending.id)
        _, verified = jobs.read_verified(pending.id)
    assert verified is not None
    path = runtime.database
    path.chmod(0o600)
    grant = ArchiveGrant(
        tmp_path, path.relative_to(tmp_path), uuid4(), frozenset({mission})
    )
    return (
        grant,
        mission,
        path,
        rid,
        pending.id,
        http_events,
        job_events,
        verified,
        worker,
        resolver,
    )


def test_federated_archives_parity_redaction_and_relocation(archive, monkeypatch):
    grant, mission, path, rid, job, http, jobs, verified, worker, resolver = archive
    original = path.read_bytes()

    def forbid(*_args, **_kwargs):
        pytest.fail("Archive consultation attempted an effect")

    monkeypatch.setattr("socket.socket", forbid)
    monkeypatch.setattr("subprocess.Popen", forbid)
    monkeypatch.setattr(worker, "exchange", forbid)
    monkeypatch.setattr(resolver, "resolve", forbid)

    whole = read_page(grant, mission, STREAMS)
    paged = []
    cursor = None
    while True:
        page = read_page(grant, mission, STREAMS, limit=2, after=cursor)
        paged.extend(page.events)
        cursor = page.next_cursor
        if cursor is None:
            break
    assert tuple(paged) == whole.events
    traversal = tuple(iter_pages(grant, mission, STREAMS, limit=2))
    assert tuple(event for page in traversal for event in page.events) == whole.events
    assert page_view(traversal[0]) == page_view(
        read_page(grant, mission, STREAMS, limit=2)
    )
    assert traversal[-1].next_cursor is None
    assert (
        len({event.event_id for event in paged})
        == len(paged)
        == len(http) + len(jobs) + 1
    )
    assert len([e for e in paged if e.source.kind == "web.refusal"]) == 1
    assert [
        (e.sequence, e.state) for e in paged if e.source.kind == "web.request_event"
    ] == [(i, row["state"]) for i, row in enumerate(http, 1)]
    assert [e.state for e in paged if e.source.kind == "pentest.job_event"] == [
        x.state for x in jobs
    ]
    proofs = [ref for e in paged for role, ref in e.references if role is Role.RECEIPT]
    assert {(r.key, r.sha256) for r in proofs} == {
        (rid, http[-1]["evidence_sha256"]),
        (job, verified.receipt.record_sha256),
    }
    assert all(r.status is Availability.VERIFIED for r in proofs)
    assert all(e.attempt_id.status is Availability.UNAVAILABLE for e in paged)
    assert "web.denials_historical_window" in whole.gaps
    report = json.dumps(page_view(whole))
    for secret in ("canary-", "secret-", "http://target", "127.0.0.1", str(path)):
        assert secret not in report
    assert path.read_bytes() == original

    relocated = grant.root / "relocated.db"
    shutil.copy2(path, relocated)
    moved = replace(grant, relative_database=relocated.relative_to(grant.root))
    assert read_page(moved, mission, STREAMS) == whole


def test_archive_access_rejects_escape_permissions_links_and_sidecars(archive):
    grant, mission, path, *_ = archive
    with pytest.raises(PermissionError, match="outside"):
        read_page(grant, uuid4(), STREAMS)
    with pytest.raises(PermissionError):
        read_page(replace(grant, relative_database=path), mission, STREAMS)
    unused = grant.relative_database.with_name("canary-missing.db")
    with pytest.raises(PermissionError) as problem:
        read_page(replace(grant, relative_database=unused), mission, STREAMS)
    assert "canary-" not in str(problem.value)
    with pytest.raises(PermissionError):
        read_page(
            replace(
                grant,
                relative_database=grant.relative_database.parent / ".." / path.name,
            ),
            mission,
            STREAMS,
        )
    alias = path.with_name("symbolic.db")
    alias.symlink_to(path)
    with pytest.raises(PermissionError):
        read_page(
            replace(grant, relative_database=alias.relative_to(grant.root)),
            mission,
            STREAMS,
        )
    hardlink = path.with_name("hard.db")
    os.link(path, hardlink)
    with pytest.raises(PermissionError):
        read_page(grant, mission, STREAMS)
    hardlink.unlink()
    path.chmod(0o644)
    with pytest.raises(PermissionError):
        read_page(grant, mission, STREAMS)
    path.chmod(0o600)
    path.with_name(path.name + "-wal").touch()
    with pytest.raises(ValueError, match="sidecars"):
        read_page(grant, mission, STREAMS)


@pytest.mark.parametrize("change", ["permissions", "contents", "sidecar"])
def test_traversal_rechecks_archive_before_delivering_next_page(archive, change):
    grant, mission, path, *_ = archive
    pages = iter_pages(grant, mission, STREAMS, limit=1)
    assert next(pages).next_cursor is not None
    if change == "permissions":
        path.chmod(0o644)
    elif change == "sidecar":
        path.with_name(path.name + "-wal").touch()
    else:
        with sqlite3.connect(path) as db:
            db.execute("UPDATE web_http_denials SET code='changed'")
    with pytest.raises((PermissionError, ValueError)):
        next(pages)


def test_traversal_resolves_each_http_history_once(archive, monkeypatch):
    grant, mission, _, rid, *_ = archive
    reads = []
    original = WebStore._event_records

    def counted(store, request_id, row=None):
        reads.append(request_id)
        return original(store, request_id, row)

    monkeypatch.setattr(WebStore, "_event_records", counted)
    pages = tuple(iter_pages(grant, mission, STREAMS, limit=1))
    assert len(pages) > 1
    assert reads == [rid]


@pytest.mark.parametrize("kind", ["pentest_mission", "web_receipt", "private_error"])
def test_federation_propagates_binding_errors(archive, kind):
    grant, mission, path, rid, job, *_ = archive
    with sqlite3.connect(path) as db:
        if kind == "pentest_mission":
            db.execute(
                "UPDATE pentest_job_events SET mission_id=? WHERE job_id=?",
                (str(uuid4()), str(job)),
            )
        elif kind == "web_receipt":
            db.execute(
                "UPDATE web_http_evidence SET payload_sha256=? WHERE request_id=?",
                ("0" * 64, str(rid)),
            )
        else:
            db.execute("UPDATE web_http_denials SET recorded_at='canary-timestamp'")
    with pytest.raises(ArchiveIntegrityError) as problem:
        read_page(grant, mission, STREAMS)
    with pytest.raises(ArchiveIntegrityError):
        next(iter_pages(grant, mission, STREAMS, limit=1))
    assert "canary-" not in str(problem.value)
    assert problem.value.__suppress_context__


def test_availability_scope_units_and_cursor(archive):
    grant, mission, _, _, _, *_ = archive
    page = read_page(grant, mission, STREAMS, limit=1)
    assert page.next_cursor is not None
    with pytest.raises(ValueError, match="Cursor"):
        read_page(grant, mission, (WEB,), after=page.next_cursor)
    with pytest.raises(ValueError, match="availability"):
        Observed(Availability.NOT_APPLICABLE, 0)
    with pytest.raises(ValueError, match="verifier"):
        Reference(
            "web.receipt",
            Scope(grant.archive_id, mission),
            uuid4(),
            Availability.VERIFIED,
        )
    with pytest.raises(ValueError, match="typed"):
        Extension("web.test", 1, (("value", "canary-secret"),))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="measurement"):
        Measurement(
            "cpu",
            Unit.MICROSECONDS,
            "worker",
            page.events[0].source,
            Observed(Availability.RECORDED, float("nan")),
        )
    other = replace(page.events[0].source, scope=Scope(grant.archive_id, uuid4()))
    with pytest.raises(ValueError, match="Cross-mission"):
        replace(page.events[0], references=((Role.RECEIPT, other),))
    assert Observed(Availability.UNAVAILABLE, reason=Missing.HISTORICAL).value is None
