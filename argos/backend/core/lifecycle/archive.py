"""Versioned local archive contracts and copy-only operations."""

import ctypes
import gzip
import hashlib
import json
import os
import sqlite3
import stat
import zlib
from collections.abc import Iterator, Mapping
from contextlib import ExitStack, closing, contextmanager, suppress
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path, PurePosixPath
from re import fullmatch
from typing import BinaryIO, Protocol
from uuid import uuid4

from .inventory import (
    SIDECARS,
    SQLITE_SUFFIXES,
    Unavailable,
    _info,
    _open_at,
    _root,
    _sqlite_read_lock,
    _stamp,
    fingerprint,
)

MAX_FILES = 1024
MAX_BYTES = 32 * 1024**3
MAX_MANIFEST = 4 * 1024**2
_BLOCK = 1024**2
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC | os.O_NOATIME
_DIR = _READ | os.O_DIRECTORY
_FORMATS = {"sqlite", "opaque", "inventory-json"}
_ROLES = {"data", "evidence", "report", "journal", "knowledge", "memory", "authority"}
_ENCODINGS = {"plain", "gzip"}


class Kind(StrEnum):
    LOGICAL = "logical_export"
    PACKAGE = "restorable_package"
    BACKUP = "authority_backup"


class State(StrEnum):
    CREATED = "created"
    VERIFIED = "verified"
    RESTORE_TESTED = "restore_tested"
    FAILED = "failed"


def _json(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("ascii")


def _fields(value: object, fields: set[str]) -> dict:
    if type(value) is not dict or value.keys() != fields:
        raise Unavailable("archive_contract_invalid")
    return value


def _hash(value: object, *, size: int = 64) -> str:
    if (
        not isinstance(value, str)
        or not fullmatch(r"[0-9a-f]+", value)
        or len(value) != size
    ):
        raise Unavailable("archive_digest_invalid")
    return value


def _slug(value: object) -> str:
    if not isinstance(value, str) or not fullmatch(r"[a-z][a-z0-9_-]{0,62}", value):
        raise Unavailable("archive_label_invalid")
    return value


def _path(value: object) -> str:
    if (
        not isinstance(value, str)
        or not value.isprintable()
        or len(value) > 768
        or "\\" in value
    ):
        raise Unavailable("archive_path_invalid")
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or not 2 <= len(path.parts) <= 32
        or ".." in path.parts
        or path.as_posix() != value
        or any(len(part.encode("utf-8")) > 255 for part in path.parts)
        or value.endswith(SIDECARS)
    ):
        raise Unavailable("archive_path_invalid")
    _slug(path.parts[0])
    return value


def _array(value: object, limit: int = MAX_FILES) -> list:
    if type(value) is not list or len(value) > limit:
        raise Unavailable("archive_count_limit")
    return value


@dataclass(frozen=True)
class Selection:
    path: str
    format: str
    role: str

    @classmethod
    def parse(cls, value: object):
        row = _fields(value, {"path", "format", "role"})
        if row["format"] not in _FORMATS or row["role"] not in _ROLES:
            raise Unavailable("archive_file_type_invalid")
        return cls(_path(row["path"]), row["format"], row["role"])


@dataclass(frozen=True)
class Link:
    source: str
    destination: str | None
    kind: str
    expected_sha256: str | None

    @classmethod
    def parse(cls, value: object):
        row = _fields(value, {"source", "destination", "kind", "expected_sha256"})
        return cls(
            _path(row["source"]),
            _path(row["destination"]) if row["destination"] is not None else None,
            _slug(row["kind"]),
            _hash(row["expected_sha256"])
            if row["expected_sha256"] is not None
            else None,
        )


@dataclass(frozen=True)
class Exclusion:
    path: str
    reason: str

    @classmethod
    def parse(cls, value: object):
        row = _fields(value, {"path", "reason"})
        return cls(_path(row["path"]), _slug(row["reason"]))


@dataclass(frozen=True)
class Request:
    kind: Kind
    origin_revision: str
    closure: str
    files: tuple[Selection, ...]
    dependencies: tuple[Link, ...]
    exclusions: tuple[Exclusion, ...]
    protected_ids: tuple[str, ...]

    @classmethod
    def parse(cls, value: object):
        row = _fields(
            value,
            {
                "schema_version",
                "kind",
                "origin_revision",
                "closure",
                "files",
                "dependencies",
                "exclusions",
                "protected_ids",
            },
        )
        if type(row["schema_version"]) is not int or row["schema_version"] != 1:
            raise Unavailable("archive_version_unsupported")
        request = cls(
            Kind(row["kind"]),
            _hash(row["origin_revision"], size=40),
            row["closure"],
            tuple(
                sorted(
                    map(Selection.parse, _array(row["files"])),
                    key=lambda file: file.path,
                )
            ),
            tuple(
                sorted(
                    map(Link.parse, _array(row["dependencies"], 4096)),
                    key=lambda link: _json(asdict(link)),
                )
            ),
            tuple(
                sorted(
                    map(Exclusion.parse, _array(row["exclusions"])),
                    key=lambda item: item.path,
                )
            ),
            tuple(sorted(map(_hash, _array(row["protected_ids"], 4096)))),
        )
        request.check()
        return request

    def check(self) -> None:
        names = {file.path for file in self.files}
        if not names or len(names) != len(self.files):
            raise Unavailable("archive_file_collision")
        for name in names:
            if any(
                parent.as_posix() in names for parent in PurePosixPath(name).parents
            ):
                raise Unavailable("archive_file_collision")
        exclusions = {entry.path for entry in self.exclusions}
        if len(exclusions) != len(self.exclusions) or any(
            entry == excluded or entry.startswith(excluded + "/")
            for entry in names
            for excluded in exclusions
        ):
            raise Unavailable("archive_exclusion_collision")
        if len(set(self.dependencies)) != len(self.dependencies) or any(
            edge.source not in names
            or edge.destination is not None
            and edge.destination not in names
            for edge in self.dependencies
        ):
            raise Unavailable("archive_dependency_missing")
        if self.closure not in {"declared_complete", "indeterminate"}:
            raise Unavailable("archive_closure_invalid")
        if self.closure == "declared_complete" and any(
            edge.destination is None or edge.expected_sha256 is None
            for edge in self.dependencies
        ):
            raise Unavailable("archive_dependency_indeterminate")
        if self.kind == Kind.PACKAGE and self.closure != "declared_complete":
            raise Unavailable("archive_closure_indeterminate")
        if self.kind == Kind.BACKUP and not any(
            file.role == "authority" for file in self.files
        ):
            raise Unavailable("archive_authority_missing")
        if self.kind == Kind.LOGICAL and (
            len(self.files) != 1
            or self.files[0].format != "inventory-json"
            or self.closure != "indeterminate"
        ):
            raise Unavailable("archive_export_invalid")
        if len(set(self.protected_ids)) != len(self.protected_ids):
            raise Unavailable("archive_protection_collision")

    def document(self) -> dict:
        return {"schema_version": 1, **asdict(self)}


@dataclass(frozen=True)
class Piece:
    path: str
    source_mode: int
    size: int
    sha256: str
    stored_size: int
    stored_sha256: str

    @property
    def blob(self) -> Path:
        return Path("payload", fingerprint(self.path))

    @classmethod
    def parse(cls, value: object):
        row = _fields(
            value,
            {"path", "source_mode", "size", "sha256", "stored_size", "stored_sha256"},
        )
        if type(row["source_mode"]) is not int or not 0 <= row["source_mode"] <= 0o777:
            raise Unavailable("archive_mode_invalid")
        if any(
            type(row[key]) is not int or not 0 <= row[key] <= MAX_BYTES
            for key in ("size", "stored_size")
        ):
            raise Unavailable("archive_size_invalid")
        return cls(
            _path(row["path"]),
            row["source_mode"],
            row["size"],
            _hash(row["sha256"]),
            row["stored_size"],
            _hash(row["stored_sha256"]),
        )


@dataclass(frozen=True)
class Manifest:
    request: Request
    encoding: str
    pieces: tuple[Piece, ...]

    def payload(self) -> dict:
        return {
            "schema_version": 1,
            "request": self.request.document(),
            "encoding": self.encoding,
            "pieces": [asdict(piece) for piece in self.pieces],
            "verifiers": ["sha256-v1", "sqlite-integrity-v1", "declared-closure-v1"],
        }

    @property
    def id(self) -> str:
        return fingerprint(self.payload())

    def document(self) -> dict:
        return {"id": self.id, **self.payload()}

    def check(self) -> None:
        if self.encoding not in _ENCODINGS or [piece.path for piece in self.pieces] != [
            file.path for file in self.request.files
        ]:
            raise Unavailable("archive_manifest_inconsistent")
        if any(
            sum(getattr(piece, key) for piece in self.pieces) > MAX_BYTES
            for key in ("size", "stored_size")
        ):
            raise Unavailable("archive_size_limit")
        if self.encoding == "plain" and any(
            (p.size, p.sha256) != (p.stored_size, p.stored_sha256) for p in self.pieces
        ):
            raise Unavailable("archive_manifest_inconsistent")
        hashes = {piece.path: piece.sha256 for piece in self.pieces}
        if any(
            edge.expected_sha256 is not None
            and hashes.get(edge.destination or "") != edge.expected_sha256
            for edge in self.request.dependencies
        ):
            raise Unavailable("archive_dependency_fingerprint_differs")

    @classmethod
    def parse(cls, raw: bytes, expected: str):
        value = json.loads(raw)
        row = _fields(
            value,
            {"id", "schema_version", "request", "encoding", "pieces", "verifiers"},
        )
        manifest = cls(
            Request.parse(row["request"]),
            row["encoding"],
            tuple(map(Piece.parse, _array(row["pieces"]))),
        )
        manifest.check()
        if manifest.id != expected or _json(manifest.document()) != raw:
            raise Unavailable("archive_manifest_fingerprint_differs")
        return manifest


@contextmanager
def _directory(root: int, relative: Path) -> Iterator[int]:
    fd = _open_at(root, relative, _DIR)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise Unavailable("archive_directory_not_private")
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _parents(root: int, relative: Path) -> Iterator[int]:
    with ExitStack() as stack:
        parent = root
        for part in relative.parts:
            try:
                os.mkdir(part, 0o700, dir_fd=parent)
            except FileExistsError:
                pass
            else:
                os.fsync(parent)
            parent = stack.enter_context(_directory(parent, Path(part)))
        yield parent


@contextmanager
def _existing(root: int, path: Path, limit: int) -> Iterator[BinaryIO]:
    with _directory(root, path.parent) as parent:
        info = _info(parent, path.name)
        if (
            info is None
            or not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_uid != os.geteuid()
            or info.st_mode & 0o022
            or info.st_size > limit
        ):
            raise Unavailable("archive_source_unavailable")
        fd = _open_at(root, path, _READ)
        with os.fdopen(fd, "rb") as handle:
            if _stamp(os.fstat(fd)) != _stamp(info):
                raise Unavailable("archive_source_changed")
            yield handle
            current = _info(parent, path.name)
            if (
                current is None
                or _stamp(current) != _stamp(info)
                or _stamp(os.fstat(fd)) != _stamp(info)
            ):
                raise Unavailable("archive_source_changed")
            replay = _open_at(root, path, _READ)
            try:
                if _stamp(os.fstat(replay)) != _stamp(info):
                    raise Unavailable("archive_source_changed")
            finally:
                os.close(replay)


@contextmanager
def _new(root: int, path: Path, *, parents: bool = False) -> Iterator[BinaryIO]:
    directories = (
        _parents(root, path.parent) if parents else _directory(root, path.parent)
    )
    with directories as parent:
        fd = os.open(
            path.name,
            os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
            0o600,
            dir_fd=parent,
        )
        with os.fdopen(fd, "w+b") as handle:
            yield handle
            handle.flush()
            os.fchmod(fd, 0o400)
            os.fsync(fd)
        os.fsync(parent)


class _Reader(Protocol):
    def read(self, size: int, /) -> bytes: ...


class _Writer(Protocol):
    def write(self, data: bytes, /) -> int: ...


def _copy(source: _Reader, target: _Writer | None, limit: int) -> tuple[int, str]:
    count = 0
    digest = hashlib.sha256()
    while chunk := source.read(min(_BLOCK, limit - count + 1)):
        count += len(chunk)
        if count > limit:
            raise Unavailable("archive_size_limit")
        digest.update(chunk)
        if target is not None:
            target.write(chunk)
    return count, digest.hexdigest()


def _rename(root: int, old: str, new: str, directory: int) -> None:
    expected = os.fstat(directory)
    if not os.path.samestat(os.stat(old, dir_fd=root, follow_symlinks=False), expected):
        raise Unavailable("archive_stage_changed")
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(root, os.fsencode(old), root, os.fsencode(new), 1) != 0:
        raise OSError(ctypes.get_errno(), "archive_install_failed")
    if not os.path.samestat(os.stat(new, dir_fd=root, follow_symlinks=False), expected):
        raise Unavailable("archive_stage_changed")
    os.fsync(root)


@contextmanager
def _stage(root: int) -> Iterator[tuple[str, int]]:
    name = ".stage-" + uuid4().hex
    os.mkdir(name, 0o700, dir_fd=root)
    os.fsync(root)
    with _directory(root, Path(name)) as fd:
        try:
            yield name, fd
        except (Exception, KeyboardInterrupt):
            # Recording can itself fail when the filesystem is full. A hidden
            # stage without a completed manifest remains incomplete.
            current = _info(root, name)
            if current is None or not os.path.samestat(current, os.fstat(fd)):
                raise
            with suppress(OSError, ValueError):
                with _new(fd, Path("failure.json")) as receipt:
                    receipt.write(
                        _json(
                            {
                                "schema_version": 1,
                                "state": State.FAILED,
                                "recorded_at": datetime.now(UTC).isoformat(),
                            }
                        )
                    )
            raise


def _space(root: int, required: int) -> None:
    info = os.fstatvfs(root)
    if required > info.f_bavail * info.f_frsize:
        raise Unavailable("archive_space_insufficient")


def _status(
    root: int,
    identifier: str,
    state: State,
    *,
    operation: str,
    destination: str | None = None,
) -> dict:
    binding = {
        "schema_version": 1,
        "manifest_id": identifier,
        "state": state,
        "operation": operation,
        "destination": destination,
    }
    result = {**binding, "recorded_at": datetime.now(UTC).isoformat()}
    name = (uuid4().hex if state == State.FAILED else fingerprint(binding)) + ".json"
    temporary = ".receipt-" + uuid4().hex
    with _parents(root, Path("catalog", identifier)) as catalog:
        if _info(catalog, name) is not None:
            return _read_status(catalog, name, binding)
        try:
            with _new(catalog, Path(temporary)) as receipt:
                receipt.write(_json(result))
            fd = _open_at(catalog, Path(temporary), _READ)
            try:
                _rename(catalog, temporary, name, fd)
            finally:
                os.close(fd)
        except FileExistsError:
            with suppress(FileNotFoundError):
                os.unlink(temporary, dir_fd=catalog)
            return _read_status(catalog, name, binding)
    return result


def _read_status(directory: int, name: str, binding: dict) -> dict:
    with _existing(directory, Path(name), 2048) as source:
        raw = source.read(2049)
    receipt = _fields(json.loads(raw), {*binding, "recorded_at"})
    if (
        raw != _json(receipt)
        or any(receipt[key] != value for key, value in binding.items())
        or datetime.fromisoformat(receipt["recorded_at"]).utcoffset() is None
    ):
        raise Unavailable("archive_receipt_inconsistent")
    return receipt


def _manifest(package: int, identifier: str) -> Manifest:
    with _existing(package, Path("manifest.json"), MAX_MANIFEST) as source:
        return Manifest.parse(source.read(MAX_MANIFEST + 1), identifier)


def _sqlite_source(root: int, path: Path, handle: BinaryIO, file: Selection) -> None:
    header = os.pread(handle.fileno(), 100, 0)
    is_sqlite = header.startswith(b"SQLite format 3\0")
    if file.format != "sqlite":
        if is_sqlite or path.suffix.lower() in SQLITE_SUFFIXES:
            raise Unavailable("archive_sqlite_type_required")
        return
    _sqlite_read_lock(handle.fileno())
    # Check the header under the lock, discarding any bytes buffered earlier.
    header = os.pread(handle.fileno(), 100, 0)
    if (
        len(header) != 100
        or header[:16] != b"SQLite format 3\0"
        or header[18:20] != b"\x01\x01"
    ):
        raise Unavailable("archive_sqlite_header_unavailable")
    with _directory(root, path.parent) as parent:
        if any(_info(parent, path.name + tail) is not None for tail in SIDECARS):
            raise Unavailable("archive_sqlite_auxiliaries")


def _encoded(
    stage: int, file: Selection, source: BinaryIO, size: int, encoding: str
) -> Piece:
    source_mode = stat.S_IMODE(os.fstat(source.fileno()).st_mode) & 0o777
    blob = Path("payload", fingerprint(file.path))
    with _new(stage, blob) as target:
        if encoding == "gzip":
            with gzip.GzipFile(
                fileobj=target, mode="wb", filename="", mtime=0
            ) as compressed:
                copied, sha = _copy(source, compressed, size)
        else:
            copied, sha = _copy(source, target, size)
        if copied != size:
            raise Unavailable("archive_source_changed")
        target.seek(0)
        stored_size, stored_sha = _copy(target, None, MAX_BYTES)
    return Piece(file.path, source_mode, size, sha, stored_size, stored_sha)


def _install(root: int, stage: int, name: str, manifest: Manifest) -> dict:
    manifest.check()
    raw = _json(manifest.document())
    if len(raw) > MAX_MANIFEST:
        raise Unavailable("archive_manifest_limit")
    with _new(stage, Path("manifest.json")) as output:
        output.write(raw)
    _rename(root, name, "package-" + manifest.id, stage)
    return _status(root, manifest.id, State.CREATED, operation="create")


def capture(
    workspace: Path, roots: Mapping[str, Path], request: Request, *, encoding: str
) -> dict:
    """Pin and lock declared sources, copy bytes and publish an immutable manifest."""
    request.check()
    if (
        request.kind == Kind.LOGICAL
        or encoding not in _ENCODINGS
        or any(file.format == "inventory-json" for file in request.files)
    ):
        raise Unavailable("archive_profile_invalid")
    aliases = {file.path.split("/", 1)[0] for file in request.files}
    if aliases != set(roots) or any(
        path.is_relative_to(workspace) or workspace.is_relative_to(path)
        for path in roots.values()
    ):
        raise Unavailable("archive_roots_invalid")
    with _root(workspace) as root, _stage(root) as (name, stage), ExitStack() as stack:
        descriptors = {
            alias: stack.enter_context(_root(path)) for alias, path in roots.items()
        }
        stamps = {alias: os.fstat(fd) for alias, fd in descriptors.items()}
        identities = {(info.st_dev, info.st_ino) for info in stamps.values()}
        info = os.fstat(root)
        if len(identities) != len(roots) or (info.st_dev, info.st_ino) in identities:
            raise Unavailable("archive_roots_overlap")
        sources = []
        for file in request.files:
            alias, path = file.path.split("/", 1)
            directory = descriptors[alias]
            handle = stack.enter_context(_existing(directory, Path(path), MAX_BYTES))
            _sqlite_source(directory, Path(path), handle, file)
            sources.append((file, handle, os.fstat(handle.fileno()).st_size))
        size = sum(item[2] for item in sources)
        if size > MAX_BYTES:
            raise Unavailable("archive_size_limit")
        _space(stage, size)
        os.mkdir("payload", 0o700, dir_fd=stage)
        pieces = tuple(
            _encoded(stage, file, source, size, encoding)
            for file, source, size in sources
        )
        stack.close()
        for alias, path in roots.items():
            with _root(path) as current:
                if not os.path.samestat(os.fstat(current), stamps[alias]):
                    raise Unavailable("archive_root_changed")
        return _install(root, stage, name, Manifest(request, encoding, pieces))


def export_inventory(
    workspace: Path, revision: str, document: dict, *, encoding: str
) -> dict:
    """Package a caller-generated lifecycle projection for consultation."""
    if encoding not in _ENCODINGS:
        raise Unavailable("archive_encoding_invalid")
    file = Selection("export/inventory.json", "inventory-json", "data")
    request = Request(
        Kind.LOGICAL, _hash(revision, size=40), "indeterminate", (file,), (), (), ()
    )
    raw = _json(document)
    with _root(workspace) as root, _stage(root) as (name, stage):
        os.mkdir("payload", 0o700, dir_fd=stage)
        with _new(stage, Path("payload", fingerprint(file.path))) as output:
            output.write(gzip.compress(raw, mtime=0) if encoding == "gzip" else raw)
            output.seek(0)
            stored_size, stored_sha = _copy(output, None, MAX_BYTES)
        piece = Piece(
            file.path,
            0o400,
            len(raw),
            hashlib.sha256(raw).hexdigest(),
            stored_size,
            stored_sha,
        )
        return _install(root, stage, name, Manifest(request, encoding, (piece,)))


def _decode(package: int, piece: Piece, encoding: str, target: BinaryIO | None) -> None:
    with _existing(package, piece.blob, piece.stored_size) as source:
        if _copy(source, None, piece.stored_size) != (
            piece.stored_size,
            piece.stored_sha256,
        ):
            raise Unavailable("archive_stored_fingerprint_differs")
        source.seek(0)
        if encoding == "gzip":
            with gzip.GzipFile(fileobj=source, mode="rb") as uncompressed:
                actual = _copy(uncompressed, target, piece.size)
        else:
            actual = _copy(source, target, piece.size)
        if actual != (piece.size, piece.sha256):
            raise Unavailable("archive_payload_fingerprint_differs")


def _sqlite_verify(copy: BinaryIO) -> None:
    copy.flush()
    uri = f"file:/proc/self/fd/{copy.fileno()}?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA temp_store=MEMORY")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise Unavailable("archive_sqlite_inconsistent")
        if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise Unavailable("archive_sqlite_foreign_key")


def _materialize(
    package: int, scratch: int, manifest: Manifest, *, restore: bool
) -> None:
    _space(scratch, sum(piece.size for piece in manifest.pieces))
    for file, piece in zip(manifest.request.files, manifest.pieces, strict=True):
        if file.format == "sqlite" or restore:
            with _new(scratch, Path(file.path), parents=True) as copy:
                _decode(package, piece, manifest.encoding, copy)
                if file.format == "sqlite":
                    _sqlite_verify(copy)
        else:
            _decode(package, piece, manifest.encoding, None)


def _seal(root: int, manifest: Manifest) -> None:
    parents = {parent for item in manifest.pieces for parent in Path(item.path).parents}
    for parent in sorted(
        parents, key=lambda value: (-len(value.parts), value.as_posix())
    ):
        with _directory(root, parent) as directory:
            os.fchmod(directory, 0o500)
            os.fsync(directory)


def verify(
    workspace: Path, identifier: str, *, restore_into: str | None = None
) -> dict:
    """Verify a package or restore it into a fresh, private isolated path."""
    identifier = _hash(identifier)
    destination = (
        "isolated-" + _slug(restore_into) if restore_into is not None else None
    )
    operation = "restore" if destination else "verify"
    with _root(workspace) as root:
        try:
            with _directory(root, Path("package-" + identifier)) as package:
                manifest = _manifest(package, identifier)
                if destination and (
                    manifest.request.kind == Kind.LOGICAL
                    or manifest.request.closure != "declared_complete"
                ):
                    raise Unavailable("archive_restore_indeterminate")
                with _stage(root) as (name, scratch):
                    _materialize(
                        package, scratch, manifest, restore=destination is not None
                    )
                    if destination:
                        with _new(scratch, Path("manifest.json")) as output:
                            output.write(_json(manifest.document()))
                        _seal(scratch, manifest)
                        _rename(root, name, destination, scratch)
                    else:
                        _discard(root, name, scratch)
        except (
            OSError,
            ValueError,
            TypeError,
            OverflowError,
            RecursionError,
            sqlite3.Error,
            EOFError,
            zlib.error,
        ):
            with suppress(OSError, ValueError):
                _status(
                    root,
                    identifier,
                    State.FAILED,
                    operation=operation,
                    destination=destination,
                )
            raise
        state = State.RESTORE_TESTED if destination else State.VERIFIED
        return _status(
            root, identifier, state, operation=operation, destination=destination
        )


def _restored_files(directory: int, manifest: Manifest) -> None:
    expected: dict[Path, set[str]] = {Path(): {"manifest.json"}}
    for piece in manifest.pieces:
        path = Path(piece.path)
        while path != Path():
            expected.setdefault(path.parent, set()).add(path.name)
            path = path.parent
    for parent, names in expected.items():
        with _directory(directory, parent) as fd:
            if set(os.listdir(fd)) != names:
                raise Unavailable("archive_restored_tree_differs")
            if stat.S_IMODE(os.fstat(fd).st_mode) != 0o500:
                raise Unavailable("archive_restored_permissions_differ")
    for file, piece in zip(manifest.request.files, manifest.pieces, strict=True):
        with _existing(directory, Path(file.path), piece.size) as source:
            if stat.S_IMODE(os.fstat(source.fileno()).st_mode) != 0o400:
                raise Unavailable("archive_restored_permissions_differ")
            if _copy(source, None, piece.size) != (piece.size, piece.sha256):
                raise Unavailable("archive_restored_fingerprint_differs")
            if file.format == "sqlite":
                _sqlite_verify(source)


def reconcile(
    workspace: Path, identifier: str, *, restore_into: str | None = None
) -> dict:
    """Recover a receipt for an existing publication without creating another copy."""
    if restore_into is None:
        return verify(workspace, identifier)
    identifier = _hash(identifier)
    destination = "isolated-" + _slug(restore_into)
    with _root(workspace) as root:
        with _directory(root, Path("package-" + identifier)) as package:
            manifest = _manifest(package, identifier)
        if (
            manifest.request.kind == Kind.LOGICAL
            or manifest.request.closure != "declared_complete"
        ):
            raise Unavailable("archive_restore_indeterminate")
        with _directory(root, Path(destination)) as restored:
            recorded = _manifest(restored, identifier)
            try:
                _restored_files(restored, recorded)
            except (OSError, ValueError, sqlite3.Error):
                with suppress(OSError, ValueError):
                    _status(
                        root,
                        identifier,
                        State.FAILED,
                        operation="restore",
                        destination=destination,
                    )
                raise
        return _status(
            root,
            identifier,
            State.RESTORE_TESTED,
            operation="restore",
            destination=destination,
        )


def _discard(root: int, name: str, stage: int) -> None:
    """Discard a successful private verification scratch by descriptor."""
    if not os.path.samestat(
        os.stat(name, dir_fd=root, follow_symlinks=False), os.fstat(stage)
    ):
        raise Unavailable("archive_stage_changed")
    for child in os.listdir(stage):
        info = _info(stage, child)
        if info is not None and stat.S_ISDIR(info.st_mode):
            with _directory(stage, Path(child)) as directory:
                _discard(stage, child, directory)
        else:
            os.unlink(child, dir_fd=stage)
    os.rmdir(name, dir_fd=root)
    os.fsync(root)
