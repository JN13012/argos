"""Explicit allowlisted JSON-compatible projections."""

from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID

from .contracts import Availability, Event, Missing, Observed, Reference, Role
from .journal import Page


def _value(value: object) -> str | int | float | None:
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat()
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, StrEnum):
        return value.value
    if value is None or type(value) in (str, int, float, bool):
        return value  # type: ignore[return-value]
    raise ValueError("Value is not an observation scalar")


def _observed[T](item: Observed[T]) -> dict:
    return dict(
        status=item.status.value, value=_value(item.value), reason=_value(item.reason)
    )


def _reference(ref: Reference) -> dict:
    return dict(
        kind=ref.kind,
        archive_id=str(ref.scope.archive_id),
        mission_id=str(ref.scope.mission_id),
        key=_value(ref.key),
        status=ref.status.value,
        sha256=ref.sha256,
        verifier=ref.verifier,
        reason=_value(ref.reason),
    )


def event_view(event: Event) -> dict:
    refs: dict[str, list[dict]] = {role.value: [] for role in Role}
    for role, ref in event.references:
        refs[role.value].append(_reference(ref))
    extension = event.extension
    return dict(
        schema_version=1,
        event_id=str(event.event_id),
        scope=str(event.source.scope.archive_id),
        mission_id=str(event.source.scope.mission_id),
        source=_reference(event.source),
        sequence=event.sequence,
        event_type=event.event_type,
        component_id=event.component_id,
        task_id=_observed(event.task_id),
        run_id=_observed(event.run_id),
        attempt_id=_observed(event.attempt_id),
        parent_event_id=_observed(event.parent_event_id),
        agent_id=_observed(event.agent_id),
        recorded_at=_value(event.recorded_at),
        occurred_at=_observed(event.occurred_at),
        category=event.category.value,
        stage=event.stage.value,
        state=event.state,
        reason_code=event.reason_code,
        references=refs,
        measurements=[
            dict(
                name=m.name,
                unit=m.unit.value,
                scope=m.scope,
                source=_reference(m.source),
                reading=_observed(m.reading),
            )
            for m in event.measurements
        ],
        extension=dict(
            namespace=extension.namespace,
            version=extension.version,
            data={name: _value(value) for name, value in extension.data},
        )
        if extension
        else None,
    )


def page_view(page: Page) -> dict:
    cursor = page.next_cursor
    return dict(
        events=[event_view(event) for event in page.events],
        next_cursor=dict(
            archive_id=str(cursor.scope.archive_id),
            mission_id=str(cursor.scope.mission_id),
            streams=list(cursor.streams),
            recorded_at=_value(cursor.recorded_at),
            event_id=str(cursor.event_id),
        )
        if cursor
        else None,
        historical_gaps=list(page.gaps),
        empty_reference_availability=dict(
            status=Availability.UNAVAILABLE.value, reason=Missing.UNRECORDED.value
        ),
    )
