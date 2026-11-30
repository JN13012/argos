"""Pure lifecycle simulation over an inventory and declared operator metadata."""

from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from re import fullmatch
from uuid import UUID

from .inventory import Inventory, fingerprint

POLICY_VERSION = 1

_ACTIVE = frozenset(
    {
        "active",
        "active_or_uncheckpointed",
        "running",
        "pending",
        "reserved",
        "analyzing",
        "paused",
    }
)
_PROTECTED = frozenset(
    {
        "backup",
        "benchmark",
        "memory",
        "knowledge",
        "knowledge_version",
        "evidence",
        "observation",
        "report",
        "journal",
        "metrics",
        "diagnostic",
        "llm_model",
        "llm_runtime",
        "sqlite_auxiliary",
    }
)


def instant(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("timezone_required")
    return parsed.astimezone(UTC)


@dataclass(frozen=True)
class Pin:
    object_id: str
    author: str
    reason: str
    recorded_at: str


@dataclass(frozen=True)
class Authority:
    pins: tuple[Pin, ...] = ()
    tests: tuple[tuple[str, str], ...] = ()

    @classmethod
    def parse(cls, value: dict):
        if (
            type(value) is not dict
            or value.keys() != {"schema_version", "pins", "test_missions"}
            or type(value["schema_version"]) is not int
            or value["schema_version"] != 1
        ):
            raise ValueError("invalid_policy_metadata")
        if not all(type(value[key]) is list for key in ("pins", "test_missions")):
            raise ValueError("invalid_policy_metadata")
        pins = {}
        for item in value["pins"]:
            if type(item) is not dict or item.keys() != {
                "object_id",
                "author",
                "reason",
                "recorded_at",
            }:
                raise ValueError("invalid_pin")
            key = item["object_id"]
            if not fullmatch("[a-f0-9]{64}", key) or key in pins:
                raise ValueError("invalid_pin_identity")
            # Only closed reasons and an opaque operator identity are exported.
            reason = item["reason"]
            if reason not in (
                "retention",
                "open_anomaly",
                "reproducibility",
                "customer_commitment",
            ):
                raise ValueError("invalid_pin_reason")
            pins[key] = Pin(
                key,
                str(UUID(item["author"])),
                reason,
                instant(item["recorded_at"]).isoformat(),
            )
        tests = {}
        for item in value["test_missions"]:
            if type(item) is not dict or item.keys() != {"mission_id", "last_activity"}:
                raise ValueError("invalid_test_attestation")
            key = str(UUID(item["mission_id"]))
            if key in tests:
                raise ValueError("duplicate_test_attestation")
            tests[key] = instant(item["last_activity"]).isoformat()
        return cls(
            tuple(pins[key] for key in sorted(pins)), tuple(sorted(tests.items()))
        )


def simulate(
    inventory: Inventory, as_of: datetime, authority: Authority | None = None
) -> dict:
    if as_of.utcoffset() is None:
        raise ValueError("timezone_required")
    as_of = as_of.astimezone(UTC)
    authority = authority if authority is not None else Authority()
    entries = {entry.id: entry for entry in inventory.entries}
    pins = {pin.object_id: pin for pin in authority.pins if pin.object_id in entries}
    tests = dict(authority.tests)
    proofs = inventory.document()
    dependencies: dict[str, list[str]] = {}
    incoming: set[str] = set()
    unresolved: set[str] = set()
    active: set[str] = set()
    interrupted: set[str] = set()
    inconsistent: set[str] = set()
    latest: dict[str, datetime] = {}
    for item in entries.values():
        if item.mission_id:
            if item.state in _ACTIVE:
                active.add(item.mission_id)
            if item.state == "interrupted":
                interrupted.add(item.mission_id)
            if item.state in {
                "unknown",
                "inconsistent",
                "excluded",
            } or item.compatibility.read in {"inconsistent", "unsupported"}:
                inconsistent.add(item.mission_id)
            if item.last_activity:
                date = instant(item.last_activity)
                latest[item.mission_id] = max(date, latest.get(item.mission_id, date))
    for link in inventory.dependencies:
        dependencies.setdefault(link.source, []).append(link.id)
        if link.destination:
            dependencies.setdefault(link.destination, []).append(link.id)
            if link.kind != "belongs_to":
                incoming.add(link.destination)
        if link.resolution == "unresolved":
            unresolved.add(link.source)
    pinned_missions = {
        entries[key].mission_id for key in pins if entries[key].mission_id
    }
    unresolved_missions = {
        entries[key].mission_id
        for key in unresolved
        if key in entries and entries[key].mission_id
    }
    duplicate_missions: set[str] = set()
    seen_missions: set[str] = set()
    for entry in entries.values():
        if entry.kind == "mission" and entry.mission_id:
            if entry.mission_id in seen_missions:
                duplicate_missions.add(entry.mission_id)
            seen_missions.add(entry.mission_id)
    decisions = []
    for entry in inventory.entries:
        key = entry.mission_id or ""
        protections = set()
        if entry.id in pins or key in pinned_missions:
            protections.add("pinned")
        if entry.state in _ACTIVE or key in active:
            protections.add("active")
        if entry.state == "interrupted" or key in interrupted:
            protections.add("interrupted")
        if entry.id in incoming:
            protections.add("referenced")
        if entry.historical:
            protections.add("historical")
        if entry.kind in _PROTECTED:
            protections.add("retained_class")
        if entry.kind == "mission" and key not in tests:
            protections.add("mission_class_unattested")
        if (
            entry.state in ("unknown", "inconsistent", "excluded")
            or key in inconsistent
        ):
            protections.add("state_indeterminate")
        if entry.id in unresolved or key in unresolved_missions:
            protections.add("dependency_unresolved")
        if key in duplicate_missions:
            protections.add("mission_identity_ambiguous")
        if inventory.issues:
            protections.add("inventory_incomplete")
        reasons = set(protections)
        if entry.compatibility.write != "verified":
            reasons.add("write_compatibility_unattested")
        if entry.compatibility.history != "complete":
            reasons.add("history_unattested")
        activity = (
            latest.get(key)
            if entry.kind == "mission"
            else (instant(entry.last_activity) if entry.last_activity else None)
        )
        if entry.kind == "mission" and key in tests:
            attested = instant(tests[key])
            activity = max(activity, attested) if activity else attested
        if activity is None:
            reasons.add("activity_unattested")
        elif activity > as_of:
            reasons.add("activity_after_simulation")
        suggestion = (
            entry.kind == "mission"
            and key in tests
            and not protections
            and entry.state in ("completed", "revoked")
            and activity is not None
            and as_of - activity >= timedelta(days=30)
        )
        decisions.append(
            {
                "object_id": entry.id,
                "effect": "review_retention" if suggestion else "retain",
                "protections": sorted(protections),
                "blocking_reasons": sorted(reasons | {"removal_disabled"}),
                "dependencies": sorted(dependencies.get(entry.id, [])),
                "last_activity": activity.isoformat() if activity else None,
                "logical_bytes_estimate": entry.logical_bytes,
                "allocated_bytes_estimate": entry.allocated_bytes,
                "estimated_reclaimable_bytes": 0,
            }
        )
    payload = {
        "schema_version": 1,
        "author_uid": inventory.uid,
        "root_id": inventory.root_id,
        "inventory_id": proofs["id"],
        "inventory_generation": proofs["generation"],
        "policy_version": POLICY_VERSION,
        "as_of": as_of.isoformat(),
        "pins": [asdict(pins[key]) for key in sorted(pins)],
        "test_missions": [
            {"mission_id": key, "last_activity": tests[key]}
            for key in sorted(tests.keys() & seen_missions)
        ],
        "decisions": decisions,
        "dependencies": proofs["dependencies"],
    }
    sha = fingerprint(payload)
    return {**payload, "id": sha, "sha256": sha}


def verify_plan(plan: dict) -> bool:
    fields = {
        "schema_version",
        "id",
        "sha256",
        "author_uid",
        "root_id",
        "inventory_id",
        "inventory_generation",
        "policy_version",
        "as_of",
        "pins",
        "test_missions",
        "decisions",
        "dependencies",
    }
    if (
        plan.keys() != fields
        or type(plan["schema_version"]) is not int
        or plan["schema_version"] != 1
        or type(plan["policy_version"]) is not int
        or plan["policy_version"] != POLICY_VERSION
    ):
        return False
    payload = {key: value for key, value in plan.items() if key not in {"id", "sha256"}}
    return plan["id"] == plan["sha256"] == fingerprint(payload)
