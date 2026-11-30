"""Project only recorded Recon revisions from the owning archive store."""

import sqlite3
from collections.abc import Iterator
from datetime import datetime
from uuid import UUID, uuid5

from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.core.observability.contracts import (
    Availability,
    Category,
    Event,
    Extension,
    Missing,
    Observed,
    Reference,
    Role,
    Scope,
    Stage,
)
from argos.backend.core.observability.journal import Stream
from argos.backend.core.observability.metrics import RunMetrics

from .store import ReconStore


def _execution_references(db, tables, scope, change):
    mission = str(scope.mission_id)
    if key := change.get("request_id"):
        row = (
            db.execute(
                "SELECT evidence_sha256 FROM web_http_requests "
                "WHERE id=? AND mission_id=?",
                (key, mission),
            ).fetchone()
            if "web_http_requests" in tables
            else None
        )
        request = (
            Reference("web.request", scope, UUID(key), Availability.RECORDED)
            if row is not None
            else Reference(
                "web.request",
                scope,
                None,
                Availability.UNAVAILABLE,
                reason=Missing.UNRESOLVED,
            )
        )
        yield Role.OBSERVATION, request
        if fingerprint := change.get("evidence_sha256"):
            receipt = (
                Reference(
                    "web.receipt", scope, UUID(key), Availability.RECORDED, fingerprint
                )
                if row is not None and row[0] == fingerprint
                else Reference(
                    "web.receipt",
                    scope,
                    None,
                    Availability.UNAVAILABLE,
                    reason=Missing.UNRESOLVED,
                )
            )
            yield Role.RECEIPT, receipt
    if key := change.get("job_id"):
        local = (
            "pentest_jobs" in tables
            and db.execute(
                "SELECT 1 FROM pentest_jobs WHERE id=? AND mission_id=?", (key, mission)
            ).fetchone()
        )
        job = (
            Reference("pentest.job", scope, UUID(key), Availability.RECORDED)
            if local
            else Reference(
                "pentest.job",
                scope,
                None,
                Availability.UNAVAILABLE,
                reason=Missing.UNRESOLVED,
            )
        )
        yield Role.EXECUTION, job
        if fingerprint := change.get("evidence_sha256"):
            proof = None
            if local:
                with JobStore(":memory:", archive=db) as jobs:
                    _, proof = jobs.read_verified(UUID(key))
            yield (
                Role.RECEIPT,
                (
                    Reference(
                        "pentest.scan_receipt",
                        scope,
                        UUID(key),
                        Availability.VERIFIED,
                        fingerprint,
                        "pentest.job_store.v1",
                    )
                    if proof is not None
                    and proof.receipt.record_sha256 == fingerprint
                    and proof.record.state == change["state"]
                    else Reference(
                        "pentest.scan_receipt",
                        scope,
                        None,
                        Availability.UNAVAILABLE,
                        reason=Missing.UNRESOLVED,
                    )
                ),
            )


def _events(db: sqlite3.Connection, scope: Scope) -> Iterator[Event]:
    tables = {
        r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")
    }
    if not tables & {"recon_revisions", "recon_revision_heads"}:
        return
    with ReconStore(":memory:", archive=db) as store:
        for sha, revision in store.revisions(scope.mission_id):
            run_id = UUID(revision["run_id"])
            number = revision["revision"]
            source = Reference(
                "recon.revision",
                scope,
                uuid5(run_id, f"recon.revision/{number}"),
                Availability.VERIFIED,
                sha,
                "recon.store.v1",
            )
            run = Reference("recon.run", scope, run_id, Availability.RECORDED)
            recorded = datetime.fromisoformat(revision["recorded_at"])
            info = (("revision", number), ("legacy_anchor", revision["legacy_anchor"]))
            for i, change in enumerate(revision["changes"], 1):
                metadata = info
                if change["index"] is not None:
                    metadata += (("stage_index", change["index"]),)
                yield Event(
                    "execution.transition",
                    f"recon.{change['component']}",
                    source,
                    recorded,
                    Stage.EXECUTION,
                    change["state"],
                    run_id=Observed(Availability.RECORDED, run_id),
                    sequence=i,
                    reason_code=change.get("reason")
                    or change.get("error")
                    or change.get("stop_reason"),
                    references=(
                        (Role.EXECUTION, run),
                        *_execution_references(db, tables, scope, change),
                    ),
                    extension=Extension("recon.revision", 1, metadata),
                )
            if revision["metrics"] is not None:
                metrics = RunMetrics.from_dict(revision["metrics"])
                yield Event(
                    "metrics.supervision",
                    "recon.supervisor",
                    source,
                    recorded,
                    Stage.EXECUTION,
                    revision["run_state"],
                    run_id=Observed(Availability.RECORDED, run_id),
                    category=Category.METRICS,
                    references=((Role.EXECUTION, run),),
                    measurements=metrics.observations(source),
                    extension=Extension("recon.revision", 1, info),
                )


RECON = Stream(
    "recon",
    _events,
    ("recon.pre_history_unavailable", "recon.native_worker_metrics_unrecorded"),
)
