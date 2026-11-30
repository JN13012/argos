"""Read-only inventory contracts and descriptor-relative source access."""

import ctypes
import errno
import hashlib
import json
import os
import sqlite3
import stat
import struct
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from platform import machine, system
from uuid import UUID

from argos.data_paths import DATA_AREAS

SQLITE_SUFFIXES = (".sqlite", ".sqlite3", ".db")
SIDECARS = ("-wal", "-shm", "-journal")
MAX_SQLITE_BYTES = 64 * 1024**2
_DIR = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_RDONLY
_VISIBLE = frozenset(
    (
        *DATA_AREAS,
        "reports",
        "osint",
        "models",
        "blobs",
        "manifests",
        "runtime",
        "cache",
        "tmp",
        "metrics",
        "diagnostics",
        "missions.sqlite3",
        "argos.sqlite3",
        "knowledge.sqlite3",
    )
)


def fingerprint(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(encoded.encode("ascii")).hexdigest()


def opaque(*parts: object) -> str:
    return fingerprint(parts)


@dataclass(frozen=True)
class Dependency:
    source: str
    destination: str | None
    kind: str
    scope: str | None = None
    expected_sha256: str | None = None
    resolution: str = "unresolved"
    reason: str | None = "reference_unverified"

    @property
    def id(self) -> str:
        return fingerprint(asdict(self))


@dataclass(frozen=True)
class Compatibility:
    schema: str | None = None
    generation: str | None = None
    writer: str | None = None
    writer_attestation: str | None = None
    read: str = "unknown"
    write: str = "unknown"
    history: str = "unknown"
    reader: str | None = None
    reasons: tuple[str, ...] = ("compatibility_unattested",)


@dataclass(frozen=True)
class Entry:
    id: str
    root_id: str
    relative_path: str
    kind: str
    uid: int
    owner: str | None = None
    state: str = "unknown"
    last_activity: str | None = None
    logical_bytes: int | None = None
    allocated_bytes: int | None = None
    format: str | None = None
    version: str | None = None
    mission_id: str | None = None
    backup_id: str | None = None
    verification: str = "metadata_only"
    compatibility: Compatibility = Compatibility()
    content_sha256: str | None = None
    historical: bool = False
    source_stamp: str | None = None
    reference_key: str | None = None
    binding_sha256: str | None = None


@dataclass(frozen=True)
class Projection:
    entries: tuple[Entry, ...] = ()
    dependencies: tuple[Dependency, ...] = ()
    compatibility: Compatibility = Compatibility()
    owner: str | None = None


Reader = Callable[[sqlite3.Connection, Entry, UUID | None, Path], Projection]
FileReader = Callable[[bytes, Entry, UUID | None, Path], Projection]


@dataclass(frozen=True)
class Inventory:
    root_id: str
    uid: int
    mission_id: str | None
    entries: tuple[Entry, ...]
    dependencies: tuple[Dependency, ...]
    issues: tuple[str, ...] = ()

    def document(self) -> dict:
        references: dict[str, list[str]] = {}
        for link in self.dependencies:
            references.setdefault(link.source, []).append(link.id)
        payload = {
            "schema_version": 1,
            "id": opaque(self.root_id, self.uid, self.mission_id),
            "root_id": self.root_id,
            "uid": self.uid,
            "mission_id": self.mission_id,
            "issues": self.issues,
            "entries": [
                {**asdict(entry), "references": references.get(entry.id, [])}
                for entry in self.entries
            ],
            "dependencies": [
                {"id": link.id, **asdict(link)} for link in self.dependencies
            ],
        }
        return {**payload, "generation": fingerprint(payload)}


class Unavailable(ValueError):
    """An expurgated, stable source diagnostic."""


def _stamp(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev,
        info.st_ino,
        info.st_mode,
        info.st_uid,
        info.st_nlink,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _info(fd: int, name: str) -> os.stat_result | None:
    try:
        return os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _private(info: os.stat_result, uid: int) -> bool:
    return info.st_uid == uid and not (info.st_mode & 0o022)


# Linux openat2 resolves the complete relative path in the kernel. Pinning only
# the immediate parent would allow it to be renamed out of the boundary.
_RESOLVE_NO_XDEV = 0x01
_RESOLVE_NO_SYMLINKS = 0x04
_RESOLVE_BENEATH = 0x08
_F_OFD_SETLK = 37


def _open_at(root: int, path: Path, flags: int, *, same_mount: bool = True) -> int:
    if system() != "Linux" or machine() not in {"x86_64", "aarch64"}:
        raise Unavailable("confined_open_unsupported")
    mask = _RESOLVE_NO_SYMLINKS | _RESOLVE_BENEATH
    if same_mount:
        mask |= _RESOLVE_NO_XDEV
    how = (ctypes.c_uint64 * 3)(flags, 0, mask)
    fd = ctypes.CDLL(None, use_errno=True).syscall(
        437,
        root,
        os.fsencode(path),
        ctypes.byref(how),
        ctypes.sizeof(how),
    )
    if fd < 0:
        raise OSError(ctypes.get_errno(), "confined_open_failed")
    return fd


@contextmanager
def _root(path: Path) -> Iterator[int]:
    if not path.is_absolute() or ".." in path.parts or path.anchor != "/":
        raise Unavailable("invalid_root")
    anchor = os.open("/", _DIR)
    try:
        fd = _open_at(anchor, path.relative_to("/"), _DIR, same_mount=False)
        try:
            info = os.fstat(fd)
            if not _private(info, os.geteuid()) or info.st_mode & 0o077:
                raise Unavailable("root_permissions")
            scan = os.open(".", _DIR | os.O_NOATIME, dir_fd=fd)
            try:
                yield scan
            finally:
                os.close(scan)
        finally:
            os.close(fd)
    finally:
        os.close(anchor)


def _checked_file(
    root: int,
    parent: int,
    relative: Path,
    info: os.stat_result,
    limit: int,
    *,
    sqlite_lock: bool = False,
) -> bytes:
    if info.st_size > limit:
        raise Unavailable("read_limit")
    fd = _open_at(
        root,
        relative,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC | os.O_NOATIME,
    )
    with os.fdopen(fd, "rb") as source:
        if _stamp(os.fstat(source.fileno())) != _stamp(info):
            raise Unavailable("source_changed")
        if sqlite_lock:
            import fcntl

            # Hold a shared OFD lock across SQLite's pending, reserved, and shared
            # bytes. It conflicts with a writer even in this Python process.
            lock = struct.pack(
                "@hhqqi4x", fcntl.F_RDLCK, os.SEEK_SET, 0x40000000, 512, 0
            )
            try:
                fcntl.fcntl(fd, _F_OFD_SETLK, lock)
            except OSError as error:
                reason = (
                    "sqlite_active"
                    if error.errno in (errno.EAGAIN, errno.EACCES)
                    else "sqlite_lock_unavailable"
                )
                raise Unavailable(reason) from None
        data = source.read(limit + 1)
        current = _info(parent, relative.name)
        if (
            current is None
            or _stamp(current) != _stamp(info)
            or _stamp(os.fstat(source.fileno())) != _stamp(info)
            or len(data) != info.st_size
        ):
            raise Unavailable("source_changed")
    return data


def _database(root: int, parent: int, relative: Path, info: os.stat_result) -> bytes:
    def auxiliaries() -> bool:
        return any(_info(parent, relative.name + tail) is not None for tail in SIDECARS)

    if auxiliaries():
        raise Unavailable("sqlite_auxiliaries_present")
    data = _checked_file(
        root, parent, relative, info, MAX_SQLITE_BYTES, sqlite_lock=True
    )
    if auxiliaries():
        raise Unavailable("sqlite_auxiliaries_present")
    if len(data) < 100 or data[:16] != b"SQLite format 3\0":
        raise Unavailable("sqlite_header_invalid")
    if data[18:20] != b"\x01\x01":
        raise Unavailable("sqlite_journal_mode_unverified")
    return data


def _kind(parts: tuple[str, ...]) -> str:
    area, name = parts[0], parts[-1].lower()
    if name.endswith(SIDECARS):
        return "sqlite_auxiliary"
    if area == "backups":
        return "backup"
    if name.endswith(SQLITE_SUFFIXES):
        return "memory" if area == "memory" else "store"
    if area == "ollama":
        return "llm_model" if "models" in parts else "llm_runtime"
    if area == "knowledge":
        return "knowledge"
    if "reports" in parts or name.startswith(
        ("report.", "coverage-", "findings-", "evidence-")
    ):
        return "report"
    if "metrics" in parts:
        return "metrics"
    if "diagnostics" in parts or name.endswith(".log"):
        return "diagnostic"
    if area in ("cache", "tmp"):
        return "cache" if area == "cache" else "temporary"
    if area == "qualification":
        return "benchmark"
    return "unknown"


def _public_path(path: Path, root_id: str, uid: int) -> str:
    allowed = _VISIBLE | {f"uid-{uid}"}
    return "/".join(
        part if part in allowed else "@" + opaque(root_id, path.parts[: index + 1])
        for index, part in enumerate(path.parts)
    )


def _same(info: os.stat_result | None, expected: os.stat_result) -> bool:
    return info is not None and _stamp(info) == _stamp(expected)


def inspect(
    root: Path,
    reader: Reader,
    *,
    mission: UUID | None = None,
    selected: tuple[Path, ...] = (),
    data_layout: bool = False,
    artifacts: tuple[Path, ...] = (),
    file_reader: FileReader | None = None,
    memory_default: bool = False,
) -> Inventory:
    uid = os.geteuid()
    for path in (*selected, *artifacts):
        if path.is_absolute() or not path.parts or ".." in path.parts:
            raise Unavailable("invalid_relative_path")
    entries: dict[str, Entry] = {}
    dependencies: list[Dependency] = []
    found: set[Path] = set()
    collisions: set[str] = set()
    databases = set(selected)
    required = databases | set(artifacts)
    if mission and not required:
        raise Unavailable("scoped_sources_required")
    if required:
        selected = tuple(
            dict.fromkeys(
                (
                    *selected,
                    *artifacts,
                    *(
                        path.with_name(path.name + tail)
                        for path in selected
                        for tail in SIDECARS
                    ),
                )
            )
        )
    if mission and memory_default:
        memory = Path("memory", f"uid-{uid}", f"{mission}.sqlite")
        selected = (
            *selected,
            memory,
            *(memory.with_name(memory.name + tail) for tail in SIDECARS),
        )

    issues: set[str] = set()
    with _root(root) as root_fd:
        root_info = os.fstat(root_fd)
        root_id = opaque(uid, root_info.st_dev, root_info.st_ino)

        def visit(parent: int, relative: Path, depth: int = 0) -> None:
            if depth > 64:
                issues.add("depth_limit")
                return
            if selected:
                names = {
                    path.parts[depth]
                    for path in selected
                    if path.parts[:depth] == relative.parts and len(path.parts) > depth
                }
            else:
                names = set(os.listdir(parent))
            for name in sorted(names):
                path = relative / name
                if (
                    data_layout
                    and not selected
                    and not depth
                    and name not in (*DATA_AREAS, "cache", "tmp")
                ):
                    continue
                if name.startswith("uid-") and name != f"uid-{uid}":
                    continue
                if (
                    len(path.parts) == 2
                    and path.parts[0] == "memory"
                    and name != f"uid-{uid}"
                ):
                    continue
                if (
                    mission
                    and path.parts[0] == "memory"
                    and depth >= 2
                    and name
                    not in (
                        f"{mission}.sqlite",
                        *(f"{mission}.sqlite{tail}" for tail in SIDECARS),
                    )
                ):
                    continue
                try:
                    info = _info(parent, name)
                    if info is None:
                        continue
                    if info.st_uid != uid:
                        if mission is None:
                            issues.add("foreign_owner_excluded")
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        if (
                            not _private(info, uid)
                            or info.st_dev != root_info.st_dev
                            or (path.parts[0] == "memory" and info.st_mode & 0o077)
                        ):
                            issues.add("directory_excluded")
                            continue
                        child = _open_at(root_fd, path, _DIR | os.O_NOATIME)
                        try:
                            if not _same(os.fstat(child), info):
                                raise Unavailable("directory_changed")
                            visit(child, path, depth + 1)
                            if not _same(_info(parent, name), info):
                                raise Unavailable("directory_changed")
                        finally:
                            os.close(child)
                        continue
                    if path in selected:
                        found.add(path)
                    is_db = path in databases or (
                        path not in artifacts and path.suffix.lower() in SQLITE_SUFFIXES
                    )
                    kind = _kind(path.parts)
                    if path in artifacts and kind == "unknown":
                        kind = "report"
                    identifier = opaque(root_id, path.as_posix())
                    entry = Entry(
                        identifier,
                        root_id,
                        _public_path(path, root_id, uid),
                        kind,
                        uid,
                        logical_bytes=info.st_size,
                        allocated_bytes=info.st_blocks * 512,
                        format="sqlite"
                        if is_db and kind != "sqlite_auxiliary"
                        else {
                            ".json": "json",
                            ".jsonl": "jsonl",
                            ".log": "text",
                            ".md": "markdown",
                            ".gguf": "gguf",
                        }.get(path.suffix.lower()),
                        owner={
                            "backup": "operator",
                            "llm_model": "ollama",
                            "llm_runtime": "ollama",
                            "knowledge": "knowledge",
                            "memory": "memory",
                            "benchmark": "qualification",
                        }.get(kind),
                        backup_id=opaque(root_id, path.parts[:2])
                        if kind == "backup"
                        else None,
                        historical=path.parts[0] in ("qualification", "backups")
                        or not data_layout,
                        source_stamp=opaque(root_id, _stamp(info)),
                    )
                    if stat.S_ISLNK(info.st_mode):
                        entry = replace(
                            entry, kind="link", state="excluded", verification="symlink"
                        )
                    elif (
                        not stat.S_ISREG(info.st_mode)
                        or info.st_nlink != 1
                        or info.st_dev != root_info.st_dev
                    ):
                        entry = replace(
                            entry, state="excluded", verification="unsafe_file"
                        )
                    elif (
                        is_db
                        and kind not in ("backup", "sqlite_auxiliary")
                        and (
                            path in databases
                            or path.parts[0] != "qualification"
                            or path.name
                            in {
                                "missions.sqlite",
                                "missions.sqlite3",
                                "review.sqlite",
                                "reviews.sqlite",
                            }
                        )
                    ):
                        try:
                            if info.st_mode & 0o077:
                                raise Unavailable("sqlite_permissions")
                            data = _database(root_fd, parent, path, info)
                            with closing(sqlite3.connect(":memory:")) as db:
                                db.deserialize(data)
                                db.execute("PRAGMA temp_store=MEMORY")
                                db.execute("PRAGMA trusted_schema=OFF")
                                db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
                                db.execute("PRAGMA query_only=ON")
                                snapshot = reader(db, entry, mission, path)
                            if not _same(_info(parent, name), info) or any(
                                _info(parent, name + tail) is not None
                                for tail in SIDECARS
                            ):
                                raise Unavailable("source_changed")
                            entry = replace(
                                entry,
                                owner=snapshot.owner or entry.owner,
                                compatibility=snapshot.compatibility,
                                version=snapshot.compatibility.schema,
                                verification="snapshot_read",
                                content_sha256=hashlib.sha256(data).hexdigest(),
                                state="inconsistent"
                                if snapshot.compatibility.read == "inconsistent"
                                else "unknown",
                            )
                            for item in snapshot.entries:
                                if item.id in entries:
                                    collisions.add(item.id)
                                    issues.add("object_identity_collision")
                                else:
                                    entries[item.id] = item
                            dependencies.extend(snapshot.dependencies)
                        except (OSError, sqlite3.Error, Unavailable) as error:
                            reason = (
                                str(error)
                                if isinstance(error, Unavailable)
                                else "sqlite_unavailable"
                            )
                            entry = replace(
                                entry,
                                verification=reason,
                                compatibility=Compatibility(reasons=(reason,)),
                                state="active_or_uncheckpointed"
                                if reason
                                in {
                                    "sqlite_active",
                                    "sqlite_auxiliaries_present",
                                    "sqlite_journal_mode_unverified",
                                }
                                else "unknown",
                            )
                    elif (
                        file_reader
                        and kind in {"backup", "report", "benchmark"}
                        and path.suffix == ".json"
                    ):
                        try:
                            raw = _checked_file(
                                root_fd, parent, path, info, 8 * 1024**2
                            )
                            projection = file_reader(raw, entry, mission, path)
                            for item in projection.entries:
                                entries[item.id] = item
                            dependencies.extend(projection.dependencies)
                            if entry.id in entries:
                                continue
                        except (OSError, ValueError, RecursionError):
                            entry = replace(
                                entry, verification="file_metadata_unavailable"
                            )
                    if path in databases and entry.verification != "snapshot_read":
                        issues.add("selected_source_unavailable")
                    if mission is None:
                        entries[entry.id] = entry
                    if kind == "sqlite_auxiliary" and mission is None:
                        base = path.with_name(name.rsplit("-", 1)[0])
                        dependencies.append(
                            Dependency(
                                entry.id,
                                opaque(root_id, base.as_posix()),
                                "sqlite_auxiliary",
                            )
                        )
                except (OSError, Unavailable):
                    # A partially observed tree cannot justify a removal suggestion.
                    raise Unavailable("source_tree_unstable") from None

        visit(root_fd, Path())
        # Reopen from the namespace to detect replacement of an ancestor or root.
        with _root(root) as current:
            if not _same(os.fstat(current), root_info):
                raise Unavailable("root_changed")
    if required - found:
        issues.add("selected_source_unavailable")
    if mission:
        dependencies = [link for link in dependencies if link.source in entries]
    for key in collisions:
        entries[key] = replace(
            entries[key], state="inconsistent", verification="identity_collision"
        )
    targets: dict[str, list[str]] = {}
    for item in entries.values():
        if item.reference_key:
            targets.setdefault(item.reference_key, []).append(item.id)
        if (
            item.kind in {"mission", "memory"}
            and item.mission_id
            and item.format == "sqlite-row"
        ):
            targets.setdefault(f"{item.kind}:{item.mission_id}", []).append(item.id)
    resolved = []
    activity: dict[str, datetime] = {}
    for link in dependencies:
        if link.destination in targets:
            candidates = targets[link.destination]
            link = replace(
                link, destination=candidates[0] if len(candidates) == 1 else None
            )
            if len(candidates) != 1:
                link = replace(
                    link, resolution="unresolved", reason="destination_ambiguous"
                )
        target = entries.get(link.destination or "")
        if link.destination is not None and (target is None or target.id in collisions):
            link = replace(
                link,
                destination=None,
                resolution="unresolved",
                reason="destination_unavailable",
            )
        elif (
            target
            and (
                link.resolution == "verified"
                or link.kind
                in {"report_receipt", "report_run", "backup_file", "memory_head"}
            )
            and link.expected_sha256
            and link.expected_sha256
            != (
                target.binding_sha256
                if link.kind == "report_run"
                else target.content_sha256
            )
        ):
            link = replace(
                link,
                resolution="unresolved",
                reason="destination_fingerprint_differs"
                if target.content_sha256
                else "destination_fingerprint_unavailable",
            )
        elif (
            target
            and link.kind == "report_receipt"
            and target.verification == "verified"
        ):
            link = replace(link, resolution="verified", reason=None)
        resolved.append(link)
        if link.kind == "belongs_to" and target and target.kind == "mission":
            source = entries.get(link.source)
            if (
                source
                and source.last_activity
                and source.mission_id == target.mission_id
            ):
                date = datetime.fromisoformat(source.last_activity)
                if date.utcoffset() is not None:
                    activity[target.id] = max(date, activity.get(target.id, date))
    for key, date in activity.items():
        entries[key] = replace(
            entries[key], last_activity=date.astimezone(UTC).isoformat()
        )
    return Inventory(
        root_id,
        uid,
        str(mission) if mission else None,
        tuple(sorted(entries.values(), key=lambda item: item.id)),
        tuple(sorted(set(resolved), key=lambda link: link.id)),
        tuple(sorted(issues)),
    )
