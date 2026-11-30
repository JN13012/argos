"""HTTP compatibility facts that remain separate from writer attribution."""

import sqlite3
from uuid import UUID

from argos.backend.core.lifecycle.inventory import Compatibility

from .receipts import FINAL_STATES


def compatibility(
    db: sqlite3.Connection, tables: set[str], mission: UUID | None
) -> Compatibility:
    reasons = [
        "http_pre_c2_global_refusal_truncation",
        "http_pre_c2_terminal_without_measurement",
        "no_independent_history_reference",
        "writer_unattested",
    ]
    if "web_http_version" not in tables:
        return Compatibility(
            write="blocked", reasons=(*reasons, "http_version_unavailable")
        )
    if [row[0] for row in db.execute("SELECT version FROM web_http_version")] != [1]:
        return Compatibility(
            read="unsupported",
            write="blocked",
            reasons=(*reasons, "http_version_unsupported"),
        )
    retention = "web_http_denial_retention" in tables
    bound = None
    if retention:
        marker = [
            row[0]
            for row in db.execute(
                "SELECT legacy_through FROM web_http_denial_retention WHERE singleton=1"
            )
        ]
        if len(marker) != 1 or type(marker[0]) is not int or marker[0] < 0:
            return Compatibility(
                schema="web_http_v1",
                read="inconsistent",
                write="blocked",
                reasons=(*reasons, "http_retention_marker_invalid"),
            )
        if mission is None:
            bound = str(marker[0])
    if not retention:
        reasons.append("http_retention_marker_missing")
    if "web_http_requests" in tables:
        qualifier, args = (
            (" AND r.mission_id=?", (str(mission),)) if mission else ("", ())
        )
        states = ", ".join("?" for _ in FINAL_STATES)
        unmatched = (
            " AND NOT EXISTS (SELECT 1 FROM web_http_measurements m "
            "WHERE m.request_id=r.id AND m.mission_id=r.mission_id)"
            if "web_http_measurements" in tables
            else ""
        )
        if db.execute(
            f"SELECT 1 FROM web_http_requests r WHERE r.state IN ({states})"
            + qualifier
            + unmatched
            + " LIMIT 1",
            (*sorted(FINAL_STATES), *args),
        ).fetchone():
            reasons.append("http_terminal_measurement_missing")
    return Compatibility(
        schema="web_http_v1",
        generation=(
            f"retention_boundary:{bound}"
            if bound is not None
            else "retention_marker_present"
            if retention
            else "legacy_layout"
        ),
        read="recognized",
        write="blocked",
        reader="web.archive.v1",
        reasons=tuple(reasons),
    )


def discovery_runs(db: sqlite3.Connection, mission: UUID | None):
    from .frontier import Frontier

    sql = "SELECT id,mission_id,payload_sha256 FROM web_discovery_runs"
    rows = (
        db.execute(sql + " WHERE mission_id=?", (str(mission),))
        if mission
        else db.execute(sql)
    )
    frontier = Frontier(db)
    for key, owner, digest in rows:
        identifier = UUID(key)
        yield UUID(owner), identifier, digest, frontier.run(identifier)


def report_binding(
    document: dict,
) -> tuple[UUID, UUID, str, str, list[tuple[UUID, str]]] | None:
    """Recognize the W6 versioned export envelopes and typed receipt pointers."""
    from .contracts import _digest
    from .evidence_index import INDEX_IDENTITY, INDEX_VERSION

    identity = {"schema_version", *INDEX_IDENTITY}
    for collection in ("receipts", "families", "findings"):
        if set(document) != identity | {collection}:
            continue
        if (
            type(document["schema_version"]) is not int
            or document["schema_version"] != INDEX_VERSION
            or type(document[collection]) is not list
        ):
            raise ValueError("unsupported_report_schema")
        configuration = document["configuration_sha256"]
        _digest(configuration)
        receipts = []
        if collection == "receipts":
            for item in document["receipts"]:
                sha = item["sha256"]
                _digest(sha)
                receipts.append((UUID(item["request_id"]), sha))
        return (
            UUID(document["mission_id"]),
            UUID(document["run_id"]),
            configuration,
            collection,
            receipts,
        )
    return None
