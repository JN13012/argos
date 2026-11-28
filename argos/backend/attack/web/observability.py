"""Projection of verified HTTP request histories and surviving admission refusals."""

import sqlite3
from collections.abc import Iterator
from datetime import datetime
from uuid import UUID

from argos.backend.core.observability.contracts import (
    Availability,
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

from .contracts import WebErrorCode
from .receipts import FINAL_STATES, WebIntegrityError
from .store import WebStore

_STATES = frozenset({"pending", "reserved", "running", *FINAL_STATES})
_DECISIONS = frozenset(
    {
        "submitted",
        "resumed",
        "reserved",
        "dispatched",
        "terminal",
        "no_redirect",
        "partial_response",
        "follow_disabled",
        "ambiguous_location",
        "redirect_limit",
        "redirect_denied",
        "https_downgrade",
        "redirect_cycle",
    }
)
_ERRORS = frozenset(code.value for code in WebErrorCode)


def _events(db: sqlite3.Connection, scope: Scope) -> Iterator[Event]:
    tables = {
        row[0]
        for row in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")
    }
    if "web_http_denials" in tables:
        legacy_through = None
        if "web_http_denial_retention" in tables:
            marker = db.execute(
                "SELECT legacy_through FROM web_http_denial_retention WHERE singleton=1"
            ).fetchone()
            if marker is None or type(marker[0]) is not int or marker[0] < 0:
                raise WebIntegrityError("HTTP refusal retention boundary differs")
            legacy_through = marker[0]
        for row in db.execute(
            "SELECT sequence,request_id,code,recorded_at "
            "FROM web_http_denials WHERE mission_id=?",
            (str(scope.mission_id),),
        ):
            # The refusal links an attempted request ID, not a persisted HTTP request.
            source = Reference(
                "web.refusal", scope, row["sequence"], Availability.RECORDED
            )
            yield Event(
                "policy.refusal",
                "web.admission",
                source,
                datetime.fromisoformat(row["recorded_at"]),
                Stage.POLICY,
                "denied",
                sequence=row["sequence"],
                run_id=Observed(Availability.RECORDED, UUID(row["request_id"])),
                reason_code=row["code"]
                if row["code"] in _ERRORS
                else "reason_unavailable",
                references=((Role.POLICY, source),),
                extension=Extension(
                    "web.refusal",
                    1,
                    (("post_retention", row["sequence"] > legacy_through),),
                )
                if legacy_through is not None
                else None,
            )
    if "web_http_requests" not in tables:
        return
    has_metrics = "web_http_measurements" in tables
    if (
        has_metrics
        and db.execute(
            "SELECT 1 FROM web_http_measurements m "
            "LEFT JOIN web_http_requests r ON r.id=m.request_id "
            "WHERE m.mission_id=? "
            "AND (r.id IS NULL OR r.mission_id<>m.mission_id) LIMIT 1",
            (str(scope.mission_id),),
        ).fetchone()
    ):
        raise WebIntegrityError("Detached HTTP measurement")
    with WebStore(":memory:", archive=db) as store:
        for (key,) in db.execute(
            "SELECT id FROM web_http_requests WHERE mission_id=?",
            (str(scope.mission_id),),
        ):
            rid = UUID(key)
            row, history, receipt, ticket = store.archive_request_history(
                rid, scope.mission_id
            )
            sample = (
                store.archive_measurements(
                    rid, scope.mission_id, row["evidence_sha256"]
                )
                if has_metrics
                else None
            )
            req = Reference(
                "web.request",
                scope,
                rid,
                Availability.VERIFIED,
                row["request_sha256"],
                "web.store.v1",
            )
            configuration = Reference(
                "web.configuration",
                scope,
                scope.mission_id,
                Availability.RECORDED,
                row["configuration_sha256"],
            )
            for sequence, (entry, fingerprint) in enumerate(history, start=1):
                if entry["state"] not in _STATES:
                    raise WebIntegrityError("Unknown HTTP state in archive")
                source = Reference(
                    "web.request_event",
                    scope,
                    rid,
                    Availability.VERIFIED,
                    fingerprint,
                    "web.store.v1",
                )
                refs: list[tuple[Role, Reference]] = [
                    (Role.EXECUTION, req),
                    (Role.ARGUMENTS, req),
                    (Role.CONFIGURATION, configuration),
                    (
                        Role.RATIONALE,
                        Reference(
                            "web.rationale",
                            scope,
                            None,
                            Availability.UNAVAILABLE,
                            reason=Missing.HISTORICAL,
                        ),
                    ),
                ]
                if (
                    entry["configuration_sha256"] != row["configuration_sha256"]
                    or entry["request_sha256"] != row["request_sha256"]
                ):
                    raise WebIntegrityError("HTTP transition request binding differs")
                if reservation := entry["reservation_sha256"]:
                    if ticket is None or reservation != ticket["reservation_sha256"]:
                        raise WebIntegrityError("HTTP transition reservation differs")
                    refs.append(
                        (
                            Role.BUDGET,
                            Reference(
                                "web.ticket",
                                scope,
                                rid,
                                Availability.VERIFIED,
                                reservation,
                                "web.store.v1",
                            ),
                        )
                    )
                native = ()
                measurements = ()
                if proof_hash := entry["evidence_sha256"]:
                    if receipt is None or proof_hash != row["evidence_sha256"]:
                        raise WebIntegrityError("HTTP transition receipt differs")
                    refs.append(
                        (
                            Role.RECEIPT,
                            Reference(
                                "web.receipt",
                                scope,
                                rid,
                                Availability.VERIFIED,
                                proof_hash,
                                "web.store.v1",
                            ),
                        )
                    )
                    response = receipt.get("response")
                    if response is not None and type(response["status"]) is int:
                        if not 100 <= response["status"] <= 599:
                            raise WebIntegrityError("Invalid HTTP receipt status")
                        native = (("http_status", response["status"]),)
                    if sample is not None and sequence == len(history):
                        metrics, sha = sample
                        metric_source = Reference(
                            "web.measurement",
                            scope,
                            rid,
                            Availability.VERIFIED,
                            sha,
                            "web.store.v1",
                        )
                        measurements = metrics.observations(metric_source)
                yield Event(
                    "execution.transition",
                    "web.http",
                    source,
                    datetime.fromisoformat(entry["at"]),
                    Stage.EXECUTION,
                    entry["state"],
                    sequence=sequence,
                    run_id=Observed(Availability.VERIFIED, rid),
                    reason_code=entry["decision"]
                    if entry["decision"] in _DECISIONS
                    else "reason_unavailable",
                    references=tuple(refs),
                    measurements=measurements,
                    extension=Extension("web.http", 1, native),
                )


WEB = Stream(
    "web",
    _events,
    (
        "web.denials_historical_window",
        "web.native_timing_unrecorded",
        "web.navigation_projection_unavailable",
    ),
)
