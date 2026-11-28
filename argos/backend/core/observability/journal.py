"""Read-only connection and federation for explicitly authorized local archives."""

import os
import sqlite3
import stat
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime
from heapq import nsmallest
from pathlib import Path
from uuid import UUID

from .contracts import Event, Scope, code

ArchiveReader = Callable[[sqlite3.Connection, Scope], Iterator[Event]]


class ArchiveIntegrityError(ValueError):
    """A source could not be verified without exposing its private values."""


@dataclass(frozen=True)
class ArchiveGrant:
    """Operator-provided local allowlist. An archive UUID survives relocation."""

    root: Path
    relative_database: Path
    archive_id: UUID
    missions: frozenset[UUID]


@dataclass(frozen=True)
class Cursor:
    scope: Scope
    streams: tuple[str, ...]
    recorded_at: datetime
    event_id: UUID


@dataclass(frozen=True)
class Page:
    events: tuple[Event, ...]
    next_cursor: Cursor | None
    gaps: tuple[str, ...]


@dataclass(frozen=True)
class Stream:
    name: str
    read: ArchiveReader
    gaps: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        code(self.name)
        for gap in self.gaps:
            code(gap)


def _private_stat(path: Path) -> os.stat_result:
    try:
        return path.lstat()
    except OSError:
        raise PermissionError("Archive path is unavailable") from None


def _archive_stamp(grant: ArchiveGrant, database: Path) -> tuple[int, ...]:
    for directory in (
        grant.root,
        *reversed(database.parents[: len(grant.relative_database.parts) - 1]),
    ):
        info = _private_stat(directory)
        if (
            not stat.S_ISDIR(info.st_mode)
            or info.st_uid != os.geteuid()
            or info.st_mode & 0o077
        ):
            raise PermissionError("Archive directory must be private and owned")
    info = _private_stat(database)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_uid != os.geteuid()
        or info.st_mode & 0o077
        or info.st_nlink != 1
    ):
        raise PermissionError("Archive must be a private regular file")
    if any(
        os.path.lexists(f"{database}{suffix}")
        for suffix in ("-wal", "-shm", "-journal")
    ):
        raise ValueError("Archive has SQLite sidecars")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _archive_path(grant: ArchiveGrant, mission_id: UUID) -> Path:
    if mission_id not in grant.missions:
        raise PermissionError("Mission is outside the archive grant")
    try:
        canonical_root = grant.root.resolve()
    except (OSError, RuntimeError):
        raise PermissionError("Archive root is unavailable") from None
    if (
        not grant.root.is_absolute()
        or canonical_root != grant.root
        or grant.relative_database.is_absolute()
        or not grant.relative_database.parts
        or ".." in grant.relative_database.parts
    ):
        raise PermissionError("Invalid archive path")
    return grant.root / grant.relative_database


@contextmanager
def open_archive(grant: ArchiveGrant, mission_id: UUID) -> Iterator[sqlite3.Connection]:
    """Use a quiescent copy. The root must be controlled by the local operator."""
    database = _archive_path(grant, mission_id)
    stamp = _archive_stamp(grant, database)
    with closing(
        sqlite3.connect(database.as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        yield db
        if _archive_stamp(grant, database) != stamp:
            raise ValueError("Archive changed during read")


def _stream_names(streams: tuple[Stream, ...], limit: int) -> tuple[str, ...]:
    names = tuple(sorted(s.name for s in streams))
    if (
        type(limit) is not int
        or not 1 <= limit <= 256
        or not names
        or len(set(names)) != len(names)
    ):
        raise ValueError("Invalid observation page")
    return names


def _events(
    db: sqlite3.Connection, scope: Scope, streams: tuple[Stream, ...]
) -> Iterator[Event]:
    for stream in streams:
        try:
            for event in stream.read(db, scope):
                if event.source.scope != scope:
                    raise ValueError("Cross-mission observation")
                yield event
        except (sqlite3.Error, ValueError, KeyError, TypeError, AttributeError):
            raise ArchiveIntegrityError(
                f"Observation source failed verification ({stream.name})"
            ) from None


def _gaps(streams: tuple[Stream, ...]) -> tuple[str, ...]:
    return tuple(sorted({gap for stream in streams for gap in stream.gaps}))


def read_page(
    grant: ArchiveGrant,
    mission_id: UUID,
    streams: tuple[Stream, ...],
    *,
    limit: int = 100,
    after: Cursor | None = None,
) -> Page:
    scope = Scope(grant.archive_id, mission_id)
    names = _stream_names(streams, limit)
    if after is not None and (
        after.scope != scope
        or after.streams != names
        or after.recorded_at.utcoffset() is None
    ):
        raise ValueError("Cursor does not match the observation view")
    floor = (after.recorded_at, after.event_id) if after else None
    with open_archive(grant, mission_id) as db:
        selected = nsmallest(
            limit + 1,
            (
                event
                for event in _events(db, scope, streams)
                if floor is None or event.order_key() > floor
            ),
            key=Event.order_key,
        )
    visible = tuple(selected[:limit])
    cursor = (
        Cursor(scope, names, *visible[-1].order_key())
        if len(selected) > limit
        else None
    )
    return Page(visible, cursor, _gaps(streams))


def iter_pages(
    grant: ArchiveGrant,
    mission_id: UUID,
    streams: tuple[Stream, ...],
    *,
    limit: int = 100,
) -> Iterator[Page]:
    """Verify once for one uninterrupted traversal of a quiescent archive.

    Keeps one mission's typed events in memory. Independent or resumable
    requests use read_page and validate their sources again.
    """
    names = _stream_names(streams, limit)
    scope = Scope(grant.archive_id, mission_id)
    database = _archive_path(grant, mission_id)
    stamp = _archive_stamp(grant, database)
    with open_archive(grant, mission_id) as db:
        events = sorted(_events(db, scope, streams), key=Event.order_key)
    gaps = _gaps(streams)
    for start in range(0, max(1, len(events)), limit):
        if _archive_stamp(grant, _archive_path(grant, mission_id)) != stamp:
            raise ValueError("Archive changed during read")
        visible = tuple(events[start : start + limit])
        cursor = (
            Cursor(scope, names, *visible[-1].order_key())
            if start + limit < len(events)
            else None
        )
        yield Page(visible, cursor, gaps)
