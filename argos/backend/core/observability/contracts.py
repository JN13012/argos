"""Domain-neutral contracts for observations projected from authoritative stores."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from math import isfinite
from re import fullmatch
from uuid import UUID, uuid5

_SCHEMA_NAMESPACE = UUID("1bb7bfa4-7972-45a9-8880-51f5f7a2edf5")


class Availability(StrEnum):
    VERIFIED = "verified"
    RECORDED = "recorded_unverified"
    UNAVAILABLE = "unavailable"
    NOT_APPLICABLE = "not_applicable"


class Missing(StrEnum):
    HISTORICAL = "historical_missing"
    UNRECORDED = "not_recorded"
    INTERRUPTED = "interrupted"
    REDACTED = "redacted"
    OUTSIDE_SNAPSHOT = "outside_snapshot"
    UNRESOLVED = "unresolved_reference"


def _available(status: Availability, present: bool, reason: Missing | None) -> None:
    if not isinstance(status, Availability) or (
        present != (status in (Availability.VERIFIED, Availability.RECORDED))
        or (status == Availability.UNAVAILABLE) != isinstance(reason, Missing)
        or (reason is not None and not isinstance(reason, Missing))
    ):
        raise ValueError("Inconsistent observation availability")


def code(value: str) -> None:
    if not fullmatch(r"[a-z][a-z0-9_.-]{0,79}", value):
        raise ValueError("Invalid observation code")


@dataclass(frozen=True)
class Observed[T]:
    status: Availability
    value: T | None = None
    reason: Missing | None = None

    def __post_init__(self) -> None:
        _available(self.status, self.value is not None, self.reason)


@dataclass(frozen=True)
class Scope:
    archive_id: UUID
    mission_id: UUID


@dataclass(frozen=True)
class Reference:
    kind: str
    scope: Scope
    key: UUID | int | None
    status: Availability
    sha256: str | None = None
    verifier: str | None = None
    reason: Missing | None = None

    def __post_init__(self) -> None:
        code(self.kind)
        _available(self.status, self.key is not None, self.reason)
        if self.key is not None and not (
            isinstance(self.key, UUID) or type(self.key) is int and self.key > 0
        ):
            raise ValueError("Invalid source identity")
        if self.sha256 is not None and (
            self.key is None or not fullmatch("[a-f0-9]{64}", self.sha256)
        ):
            raise ValueError("Invalid source digest")
        if (self.status == Availability.VERIFIED) != (self.verifier is not None):
            raise ValueError("A verified reference requires its verifier")
        if self.verifier is not None:
            code(self.verifier)


class Role(StrEnum):
    OBJECTIVE = "objective_ref"
    RATIONALE = "rationale_ref"
    POLICY = "policy_ref"
    OBSERVATION = "observations"
    CONFIGURATION = "configuration_ref"
    BUDGET = "budget_ref"
    EXECUTION = "execution_ref"
    TOOL = "tool_ref"
    ARGUMENTS = "arguments_ref"
    OUTPUT = "output_refs"
    RECEIPT = "receipt_refs"
    INTERPRETATION = "interpretation_ref"
    REPORT = "report_refs"


class Category(StrEnum):
    AUDIT = "audit"
    TRACE = "trace"
    METRICS = "metrics"
    DEBUG = "debug"


class Stage(StrEnum):
    METHODOLOGY = "methodology"
    POLICY = "policy"
    EXECUTION = "execution"
    NATIVE_RESULT = "native_result"
    INTERPRETATION = "interpretation"
    REPORTING = "reporting"


class Unit(StrEnum):
    NANOSECONDS = "ns"
    MICROSECONDS = "us"
    BYTES = "bytes"
    COUNT = "count"


@dataclass(frozen=True)
class Measurement:
    name: str
    unit: Unit
    scope: str
    source: Reference
    reading: Observed[int | float]

    def __post_init__(self) -> None:
        code(self.name)
        code(self.scope)
        value = self.reading.value
        if value is not None and (
            type(value) not in (int, float)
            or isinstance(value, float)
            and not isfinite(value)
            or value < 0
            or self.unit is Unit.COUNT
            and type(value) is not int
        ):
            raise ValueError("Invalid observation measurement")


@dataclass(frozen=True)
class Extension:
    """Versioned extension supplied by a trusted adapter. No arbitrary strings."""

    namespace: str
    version: int
    data: tuple[tuple[str, int | bool | StrEnum], ...] = ()

    def __post_init__(self) -> None:
        code(self.namespace)
        if type(self.version) is not int or self.version < 1 or len(self.data) > 16:
            raise ValueError("Invalid observation extension")
        if len(dict(self.data)) != len(self.data):
            raise ValueError("Duplicate extension field")
        for name, value in self.data:
            code(name)
            if isinstance(value, StrEnum):
                code(value)
            elif type(value) not in (bool, int):
                raise ValueError("Extension values must be typed")


def _missing_id() -> Observed[UUID]:
    return Observed(Availability.UNAVAILABLE, reason=Missing.HISTORICAL)


@dataclass(frozen=True)
class Event:
    event_type: str
    component_id: str
    source: Reference
    recorded_at: datetime
    stage: Stage
    state: str
    run_id: Observed[UUID] = field(default_factory=_missing_id)
    task_id: Observed[UUID] = field(default_factory=_missing_id)
    attempt_id: Observed[UUID] = field(default_factory=_missing_id)
    parent_event_id: Observed[UUID] = field(default_factory=_missing_id)
    agent_id: Observed[UUID] = field(default_factory=_missing_id)
    occurred_at: Observed[datetime] = field(
        default_factory=lambda: Observed(
            Availability.UNAVAILABLE, reason=Missing.UNRECORDED
        )
    )
    category: Category = Category.AUDIT
    reason_code: str | None = None
    sequence: int | None = None
    references: tuple[tuple[Role, Reference], ...] = ()
    measurements: tuple[Measurement, ...] = ()
    extension: Extension | None = None

    def __post_init__(self) -> None:
        for value in (self.event_type, self.component_id, self.state):
            code(value)
        if self.reason_code is not None:
            code(self.reason_code)
        if self.source.key is None or self.recorded_at.utcoffset() is None:
            raise ValueError(
                "An event requires an existing source and a zoned timestamp"
            )
        if (
            self.occurred_at.value is not None
            and self.occurred_at.value.utcoffset() is None
        ):
            raise ValueError("An occurrence requires a zoned timestamp")
        if self.sequence is not None and (
            type(self.sequence) is not int or self.sequence < 1
        ):
            raise ValueError("Invalid observation sequence")
        if len(self.references) > 64 or len(self.measurements) > 32:
            raise ValueError("Observation bounds exceeded")
        if any(
            ref.scope != self.source.scope
            for ref in (
                *(ref for _, ref in self.references),
                *(metric.source for metric in self.measurements),
            )
        ):
            raise ValueError("Cross-mission observation reference")

    @property
    def event_id(self) -> UUID:
        scope = self.source.scope
        # All parts are logical identities. Preserve original source keys separately.
        return uuid5(
            _SCHEMA_NAMESPACE,
            f"{scope.archive_id}/{scope.mission_id}/{self.source.kind}/"
            f"{self.source.key}/{self.sequence or 0}/{self.event_type}",
        )

    def order_key(self) -> tuple[datetime, UUID]:
        return self.recorded_at.astimezone(UTC), self.event_id
