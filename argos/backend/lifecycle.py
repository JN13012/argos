"""Compose the owner readers for the local data CLI."""

import json
import sqlite3
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from re import fullmatch
from uuid import UUID

from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.recon.lifecycle import inspect_runs
from argos.backend.attack.recon.observability import RECON
from argos.backend.attack.review.lifecycle import journal_metadata, memory_metadata
from argos.backend.attack.review.memory import VERSION as MEMORY_VERSION
from argos.backend.attack.review.workflow import VERSION as REVIEW_VERSION
from argos.backend.attack.web.lifecycle import compatibility as web_compatibility
from argos.backend.attack.web.lifecycle import discovery_runs, report_binding
from argos.backend.attack.web.observability import WEB
from argos.backend.attack.web.report_files import decode_json_object
from argos.backend.core.lifecycle.inventory import (
    Compatibility,
    Dependency,
    Entry,
    Projection,
    opaque,
)
from argos.backend.core.missions import MissionState
from argos.backend.core.observability.contracts import Availability, Reference, Scope
from argos.backend.knowledge.lifecycle import versions
from argos.backend.knowledge.storage import APPLICATION_ID, SCHEMA_VERSION

_INVALID = (
    ValueError,
    TypeError,
    KeyError,
    IndexError,
    AttributeError,
    OverflowError,
    RecursionError,
    sqlite3.Error,
)
_STATES = frozenset(
    (
        *MissionState,
        "analyzing",
        "created",
        "ready",
        "accepted",
        "planned",
        "running",
        "pending",
        "reserved",
        "interrupted",
        "completed",
        "partial",
        "cancelled",
        "failed",
        "allowed",
        "denied",
        "succeeded",
        "blocked",
        "stopped",
        "timed_out",
        "budget_exhausted",
        "skipped",
    )
)
_REFERENCES = {
    "web.request": "state",
    "web.receipt": "evidence",
    "web.ticket": "state",
    "pentest.job": "state",
    "pentest.scan_receipt": "evidence",
    "pentest.capture_metadata": "metrics",
    "recon.run": "state",
}


def timestamp(value: str | None) -> str | None:
    if value is None:
        return None
    instant = datetime.fromisoformat(value)
    return (
        instant.astimezone(UTC).isoformat() if instant.utcoffset() is not None else None
    )


def _sha(value: object) -> str | None:
    return (
        value if isinstance(value, str) and fullmatch("[a-f0-9]{64}", value) else None
    )


def _state(value: str) -> str:
    return value if value in _STATES else "unknown"


def _known(schema: str, reader: str, *, head: str | None = None) -> Compatibility:
    return Compatibility(
        schema=schema,
        generation=head,
        read="verified",
        reader=reader,
        reasons=("writer_unattested", "no_independent_history_reference"),
    )


def _entry(source: Entry, kind: str, key: str, owner: str, **fields) -> Entry:
    return Entry(
        key,
        source.root_id,
        source.relative_path,
        kind,
        source.uid,
        owner=owner,
        format="sqlite-row",
        historical=source.historical,
        **fields,
    )


def _reference_key(kind: str, mission: UUID, key: UUID | int | None) -> str:
    return opaque("reference", kind, str(mission), str(key))


def _streams(db, source, mission, mission_entry, entries, links, web):
    issues = set()
    for stream in (WEB, PENTEST, RECON):
        if stream is WEB and web.read != "recognized":
            continue
        scope = Scope(UUID(hex=source.id[:32]), mission)
        events = []
        try:
            events = list(stream.read(db, scope))
        except _INVALID:
            issues.add(f"{stream.name}_reader_inconsistent")
        for event in sorted(
            events,
            key=lambda item: (
                item.recorded_at,
                item.sequence or 0,
                str(item.source.key),
            ),
        ):
            at = timestamp(event.recorded_at.isoformat())
            namespace = stream.name

            def ref_id(ref: Reference) -> str:
                return opaque(source.id, ref.kind, str(mission), str(ref.key))

            primary = event.source
            event_id = opaque(ref_id(primary), event.event_type, event.sequence)
            kind = "metrics" if event.category == "metrics" else "journal"
            entries[event_id] = _entry(
                source,
                kind,
                event_id,
                namespace,
                mission_id=str(mission),
                state="recorded",
                last_activity=at,
                content_sha256=primary.sha256,
                verification=primary.status.value,
                compatibility=web if stream is WEB else Compatibility(),
            )
            for _, ref in event.references:
                if ref == primary:
                    continue
                if ref.scope != scope or ref.key is None:
                    links.append(
                        Dependency(
                            event_id,
                            None,
                            ref.kind,
                            str(mission),
                            reason="owner_reference_unavailable",
                        )
                    )
                    continue
                target = ref_id(ref)
                if ref.kind != "recon.run" and ref.kind.split(".")[0] == stream.name:
                    existing = entries.get(target)
                    if (
                        existing is None
                        or ref.status == Availability.VERIFIED
                        or existing.last_activity != at
                    ):
                        item_kind = _REFERENCES.get(ref.kind, "observation")
                        entries[target] = _entry(
                            source,
                            item_kind,
                            target,
                            ref.kind.split(".")[0],
                            mission_id=str(mission),
                            state=_state(event.state)
                            if item_kind == "state"
                            else "recorded",
                            last_activity=at,
                            content_sha256=ref.sha256,
                            verification=ref.status.value,
                            reference_key=_reference_key(ref.kind, mission, ref.key),
                            compatibility=web if stream is WEB else Compatibility(),
                        )
                links.append(
                    Dependency(
                        event_id,
                        target,
                        ref.kind,
                        str(mission),
                        ref.sha256,
                        "verified"
                        if ref.status == Availability.VERIFIED
                        else "recorded",
                        None,
                    )
                )
            links.append(
                Dependency(
                    event_id,
                    mission_entry(mission),
                    "belongs_to",
                    str(mission),
                    resolution="recorded",
                    reason=None,
                )
            )
            if event.measurements and kind != "metrics":
                metric_id = opaque(event_id, "metrics")
                entries[metric_id] = replace(
                    entries[event_id], id=metric_id, kind="metrics"
                )
                links.append(
                    Dependency(
                        metric_id,
                        event_id,
                        "measurement_of",
                        str(mission),
                        resolution="recorded",
                        reason=None,
                    )
                )
    return issues


def read_inventory(
    db: sqlite3.Connection, source: Entry, mission: UUID | None, path: Path
) -> Projection:
    """Consume a pinned, query-only in-memory snapshot with owner adapters."""
    db.row_factory = sqlite3.Row
    tables = {
        row["name"]
        for row in db.execute("PRAGMA table_list")
        if row["type"] == "table" and row["schema"] == "main"
    }
    entries: dict[str, Entry] = {}
    links: list[Dependency] = []
    issues: set[str] = set()
    schemas: list[Compatibility] = []
    owners = set()

    def mission_entry(key: UUID) -> str:
        return opaque(source.id, "mission", str(key))

    if "pentest_missions" in tables:
        owners.add("mission_registry")
        try:
            sql = "SELECT id,state FROM pentest_missions"
            rows = (
                db.execute(sql + " WHERE id=?", (str(mission),))
                if mission
                else db.execute(sql)
            )
            for key, state in rows:
                owner = UUID(key)
                identifier = mission_entry(owner)
                entries[identifier] = _entry(
                    source,
                    "mission",
                    identifier,
                    "mission_registry",
                    state=_state(state),
                    mission_id=str(owner),
                    verification="recorded",
                    compatibility=Compatibility(
                        schema="mission_registry",
                        read="recognized",
                        reader="mission_registry.metadata",
                        reasons=("mission_activity_unattested", "writer_unattested"),
                    ),
                )
        except _INVALID:
            issues.add("mission_registry_inconsistent")

    web = Compatibility()
    if any(name.startswith("web_http_") for name in tables):
        owners.add("web")
        try:
            web = web_compatibility(db, tables, mission)
        except _INVALID:
            web = replace(web, read="inconsistent", write="blocked")
        schemas.append(web)
    if "web_discovery_runs" in tables:
        owners.add("web")
        try:
            for owner, key, sha, run in discovery_runs(db, mission):
                identifier = opaque(
                    source.id, "web.discovery_run", str(owner), str(key)
                )
                entries[identifier] = _entry(
                    source,
                    "state",
                    identifier,
                    "web",
                    state=_state(run["status"]),
                    mission_id=str(owner),
                    version="web_discovery_v1",
                    verification="verified",
                    content_sha256=_sha(sha),
                    reference_key=_reference_key("web.discovery_run", owner, key),
                    binding_sha256=_sha(run["configuration_sha256"]),
                    compatibility=_known("web_discovery_v1", "web.frontier.v1"),
                )
        except _INVALID:
            issues.add("web_discovery_reader_inconsistent")
    if "recon_runs" in tables:
        owners.add("recon")
        try:
            runs, references, recon = inspect_runs(
                db, tables, source, mission, mission_entry
            )
            entries.update((entry.id, entry) for entry in runs)
            links.extend(references)
            schemas.append(recon)
        except _INVALID:
            issues.add("recon_reader_inconsistent")
    if "pentest_jobs" in tables or "pentest_decisions" in tables:
        owners.add("pentest")

    scoped = {UUID(item.mission_id) for item in entries.values() if item.mission_id}
    if mission:
        scoped = {mission}
    else:
        for table in (
            "web_http_requests",
            "web_http_denials",
            "pentest_jobs",
            "pentest_decisions",
            "recon_revision_heads",
            "recon_revisions",
        ):
            if table in tables:
                try:
                    for (value,) in db.execute(
                        f"SELECT DISTINCT mission_id FROM {table}"
                    ):
                        if value is not None:
                            scoped.add(UUID(value))
                except _INVALID:
                    issues.add("mission_index_inconsistent")
    for key in sorted(scoped):
        issues.update(_streams(db, source, key, mission_entry, entries, links, web))

    if "operator_decisions" in tables or "review_events" in tables:
        owners.add("review")
        try:
            for version, history, _ in journal_metadata(
                db, "review_events" in tables, mission
            ):
                first, last = history[0], history[-1]
                is_review = version == REVIEW_VERSION
                owner = UUID(
                    first["data"]["mission_id"] if is_review else first["mission"]["id"]
                )
                head = _sha(last["sha256"])
                key = str(
                    UUID(first["review_id"] if is_review else first["input"]["id"])
                )
                identifier = (
                    opaque(source.root_id, "review", str(owner), key)
                    if is_review
                    else opaque(source.id, "decision", str(owner), key)
                )
                checked = _known(version, "review.chain.v1", head=head)
                entries[identifier] = _entry(
                    source,
                    "review" if is_review else "journal",
                    identifier,
                    "review",
                    mission_id=str(owner),
                    state=_state(last["state"]) if is_review else "recorded",
                    last_activity=timestamp(last["recorded_at"]),
                    version=version,
                    verification="verified",
                    compatibility=checked,
                    content_sha256=head,
                )
                links.append(
                    Dependency(
                        identifier,
                        f"mission:{owner}",
                        "frozen_snapshot",
                        str(owner),
                        _sha(
                            first["data"]["snapshot"]["sha256"]
                            if is_review
                            else first["input"]["snapshot_sha256"]
                        ),
                        "recorded",
                        None,
                    )
                )
                for event in history if is_review else ():
                    pins = event["data"].get("pins", {})
                    if pins.get("memory_enabled"):
                        links.append(
                            Dependency(
                                identifier,
                                f"memory:{owner}",
                                "memory_head",
                                str(owner),
                                _sha(pins.get("memory_head")),
                                "recorded",
                                None,
                            )
                        )
                    for citation in pins.get("citations", ()):
                        ref = json.loads(citation["pin"])["reference"]
                        version_id = _sha(ref["version_id"])
                        collection = ref["collection"]
                        scope = (
                            UUID(collection["scope_id"])
                            if collection["scope_id"]
                            else None
                        )
                        destination = None
                        if version_id and scope in (None, owner):
                            destination = opaque(
                                source.root_id,
                                "knowledge.version",
                                collection["kind"],
                                str(scope),
                                version_id,
                            )
                        links.append(
                            Dependency(
                                identifier,
                                destination,
                                "knowledge_citation",
                                str(owner),
                                _sha(ref["sha256"]),
                                "recorded" if destination else "unresolved",
                                None if destination else "citation_scope_unavailable",
                            )
                        )
                schemas.append(
                    checked if mission else replace(checked, generation=None)
                )
        except _INVALID:
            issues.add("review_reader_inconsistent")
    if "memory_head" in tables:
        owners.add("memory")
        try:
            owner, head, at, captures = memory_metadata(db, path, mission)
            identifier = opaque(source.id, "memory", str(owner))
            checked = _known(MEMORY_VERSION, "memory.chain.v1", head=_sha(head))
            entries[identifier] = _entry(
                source,
                "memory",
                identifier,
                "memory",
                state="recorded",
                mission_id=str(owner),
                last_activity=timestamp(at),
                version=MEMORY_VERSION,
                verification="verified",
                compatibility=checked,
                content_sha256=_sha(head),
            )
            links.append(
                Dependency(
                    identifier,
                    f"mission:{owner}",
                    "belongs_to",
                    str(owner),
                    resolution="recorded",
                    reason=None,
                )
            )
            for key, sha in captures.items():
                links.append(
                    Dependency(
                        identifier,
                        opaque(source.root_id, "review", str(owner), str(UUID(key))),
                        "memory_capture",
                        str(owner),
                        _sha(sha),
                        "recorded",
                        None,
                    )
                )
            schemas.append(checked)
        except _INVALID:
            issues.add("memory_reader_inconsistent")
    if db.execute("PRAGMA application_id").fetchone()[0] == APPLICATION_ID:
        owners.add("knowledge")
        schema_version = db.execute("PRAGMA user_version").fetchone()[0]
        checked = Compatibility(
            schema=f"knowledge_{schema_version}", reader=f"knowledge.v{SCHEMA_VERSION}"
        )
        if schema_version != SCHEMA_VERSION:
            schemas.append(replace(checked, read="unsupported", write="blocked"))
        else:
            try:
                for (
                    collection,
                    key,
                    sha,
                    imported,
                    approved,
                    superseded,
                    size,
                ) in versions(db, mission):
                    if mission and collection.scope_id != mission:
                        continue
                    identifier = opaque(
                        source.root_id,
                        "knowledge.version",
                        collection.kind.value,
                        str(collection.scope_id),
                        key,
                    )
                    entries[identifier] = _entry(
                        source,
                        "knowledge_version",
                        identifier,
                        "knowledge",
                        mission_id=str(collection.scope_id)
                        if collection.scope_id
                        else None,
                        state="unknown"
                        if size is None
                        else "superseded"
                        if superseded
                        else "approved"
                        if approved
                        else "imported",
                        last_activity=timestamp(superseded or approved or imported),
                        logical_bytes=size,
                        content_sha256=sha,
                        verification="recorded",
                        version=str(schema_version),
                        compatibility=replace(checked, read="recognized"),
                    )
                    if size is None:
                        links.append(
                            Dependency(
                                identifier,
                                None,
                                "knowledge_original",
                                expected_sha256=sha,
                                reason="original_missing",
                            )
                        )
                schemas.append(replace(checked, read="recognized"))
            except _INVALID:
                issues.add("knowledge_reader_inconsistent")

    for entry in tuple(entries.values()):
        if mission is None:
            links.append(
                Dependency(
                    entry.id,
                    source.id,
                    "stored_in",
                    entry.mission_id,
                    resolution="verified",
                    reason=None,
                )
            )
        if (
            entry.mission_id
            and entry.kind != "mission"
            and entry.owner in {"web", "pentest", "recon"}
        ):
            links.append(
                Dependency(
                    entry.id,
                    mission_entry(UUID(entry.mission_id)),
                    "belongs_to",
                    entry.mission_id,
                    resolution="recorded",
                    reason=None,
                )
            )
    if issues:
        identifier = opaque(source.id, str(mission), "inconsistent")
        entries[identifier] = _entry(
            source,
            "diagnostic",
            identifier,
            "lifecycle",
            mission_id=str(mission) if mission else None,
            state="inconsistent",
            verification="inconsistent",
            compatibility=Compatibility(
                read="inconsistent", write="blocked", reasons=tuple(sorted(issues))
            ),
        )
    combined = (
        schemas[0]
        if len(schemas) == 1
        else Compatibility(
            schema="+".join(sorted({item.schema for item in schemas if item.schema}))
            or None,
            read="recognized" if schemas else "unknown",
            write="blocked"
            if any(item.write == "blocked" for item in schemas)
            else "unknown",
            reasons=tuple(
                sorted({reason for item in schemas for reason in item.reasons} | issues)
            )
            or ("compatibility_unattested",),
        )
    )
    if issues or any(item.read == "inconsistent" for item in schemas):
        combined = replace(combined, read="inconsistent", write="blocked")
    elif any(item.read == "unsupported" for item in schemas):
        combined = replace(combined, read="unsupported", write="blocked")
    return Projection(
        tuple(entries.values()),
        tuple(links),
        combined,
        "+".join(sorted(owners)) or None,
    )


def read_file(
    raw: bytes, source: Entry, mission: UUID | None, path: Path
) -> Projection:
    try:
        payload = decode_json_object(raw)
        report = report_binding(payload)
        if report is not None:
            owner, run, configuration, collection, receipts = report
            if mission is not None and owner != mission:
                return Projection()
            entry = replace(
                source,
                kind="report",
                owner="web",
                state="recorded",
                mission_id=str(owner),
                version=f"w6_{collection}_v1",
                verification="metadata_recorded",
                compatibility=Compatibility(
                    schema=f"w6_{collection}_v1",
                    read="recognized",
                    reader="web.report_files",
                    reasons=("report_snapshot_not_revalidated",),
                ),
            )
            links = [
                Dependency(
                    source.id,
                    f"mission:{owner}",
                    "belongs_to",
                    str(owner),
                    resolution="recorded",
                    reason=None,
                ),
                Dependency(
                    source.id,
                    _reference_key("web.discovery_run", owner, run),
                    "report_run",
                    str(owner),
                    configuration,
                    "recorded",
                    None,
                ),
            ]
            links.extend(
                Dependency(
                    source.id,
                    _reference_key("web.receipt", owner, key),
                    "report_receipt",
                    str(owner),
                    sha,
                    "recorded",
                    None,
                )
                for key, sha in receipts
            )
            return Projection((entry,), tuple(links))
        if source.kind == "backup" and path.name in {"before.json", "verified.json"}:
            links = []
            for group, members in payload.items():
                base = Path(group)
                if (
                    base.is_absolute()
                    or not base.parts
                    or ".." in base.parts
                    or not isinstance(members, dict)
                ):
                    raise ValueError("invalid_backup_reference")
                for rel, info in members.items():
                    child = Path(rel)
                    if (
                        child.is_absolute()
                        or ".." in child.parts
                        or not isinstance(info, dict)
                    ):
                        raise ValueError("invalid_backup_reference")
                    if sha := _sha(info.get("sha256")):
                        destination = opaque(source.root_id, (base / child).as_posix())
                        links.append(
                            Dependency(
                                source.id,
                                destination,
                                "backup_file",
                                expected_sha256=sha,
                                resolution="recorded",
                                reason=None,
                            )
                        )
            if links:
                return Projection(
                    (
                        replace(
                            source,
                            state="recorded",
                            verification="manifest_recorded",
                            version="m351_inventory",
                        ),
                    ),
                    tuple(links),
                )
    except _INVALID:
        return (
            Projection(
                (
                    replace(
                        source,
                        state="unknown",
                        verification="file_metadata_unavailable",
                    ),
                )
            )
            if mission is None
            else Projection()
        )
    return Projection()
