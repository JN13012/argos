"""Local measurements at an existing supervision boundary."""

from collections.abc import Callable
from dataclasses import dataclass, fields
from enum import StrEnum
from sys import platform
from time import monotonic_ns
from typing import TYPE_CHECKING, Any

from .contracts import Availability, Measurement, Missing, Observed, Reference, Unit

if TYPE_CHECKING or platform == "linux":
    from resource import RUSAGE_SELF, getrusage


class MetricScope(StrEnum):
    PROCESS = "process"
    PROCESS_TREE = "process_tree"
    COMPONENT = "component"
    MISSION = "mission"


@dataclass(frozen=True)
class RunMetrics:
    duration_ns: int
    wait_ns: int | None = None
    received_bytes: int | None = None
    user_us: int | None = None
    system_us: int | None = None
    peak_rss_bytes: int | None = None

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if value is None and field.name != "duration_ns":
                continue
            if type(value) is not int or not 0 <= value < 2**63:
                raise ValueError("Invalid measurement")
        if self.wait_ns is not None and self.wait_ns > self.duration_ns:
            raise ValueError("Measured wait exceeds duration")

    @classmethod
    def from_dict(cls, raw: Any) -> "RunMetrics":
        if type(raw) is not dict or raw.keys() != {f.name for f in fields(cls)}:
            raise ValueError("Invalid measurement record")
        return cls(**raw)

    def observations(self, source: Reference) -> tuple[Measurement, ...]:
        values = (
            ("duration", Unit.NANOSECONDS, MetricScope.COMPONENT, self.duration_ns),
            ("supervisor_wait", Unit.NANOSECONDS, MetricScope.COMPONENT, self.wait_ns),
            ("received_body", Unit.BYTES, MetricScope.COMPONENT, self.received_bytes),
            ("cpu_user", Unit.MICROSECONDS, MetricScope.PROCESS, self.user_us),
            ("cpu_system", Unit.MICROSECONDS, MetricScope.PROCESS, self.system_us),
            ("peak_rss_lifetime", Unit.BYTES, MetricScope.PROCESS, self.peak_rss_bytes),
            ("cpu_user", Unit.MICROSECONDS, MetricScope.PROCESS_TREE, None),
            ("cpu_system", Unit.MICROSECONDS, MetricScope.PROCESS_TREE, None),
            ("peak_memory", Unit.BYTES, MetricScope.PROCESS_TREE, None),
        )
        return tuple(
            Measurement(
                name,
                unit,
                scope,
                source,
                Observed(Availability.RECORDED, value)
                if value is not None
                else Observed(Availability.UNAVAILABLE, reason=Missing.UNRECORDED),
            )
            for name, unit, scope, value in values
        )


def _process_usage() -> tuple[int, int, int] | None:
    if platform == "linux":
        try:
            usage = getrusage(RUSAGE_SELF)
        except OSError:
            return None
        return (
            round(usage.ru_utime * 1_000_000),
            round(usage.ru_stime * 1_000_000),
            usage.ru_maxrss * 1024,
        )
    return None


class SupervisionSpan:
    """Sample the observing process and time explicit supervisor waits."""

    def __init__(self, *, observes_wait: bool = False):
        self._started = monotonic_ns()
        self._usage = _process_usage()
        self._wait = 0 if observes_wait else None

    def wait[T](self, block: Callable[[float], T], seconds: float) -> T:
        started = monotonic_ns()
        try:
            return block(seconds)
        finally:
            if self._wait is not None:
                self._wait += monotonic_ns() - started

    def sample(self, *, received_bytes: int | None = None) -> RunMetrics:
        duration = monotonic_ns() - self._started
        before, after = self._usage, _process_usage()
        return RunMetrics(
            duration,
            self._wait,
            received_bytes,
            after[0] - before[0]
            if after and before and after[0] >= before[0]
            else None,
            after[1] - before[1]
            if after and before and after[1] >= before[1]
            else None,
            after[2] if after else None,
        )
