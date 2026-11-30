"""Version and collection metadata, with no indexing or migration."""

import sqlite3
from uuid import UUID

from .contracts import Collection, CollectionKind, sha256_id
from .storage import APPLICATION_ID, SCHEMA_VERSION, CollectionDatabase


def versions(db: sqlite3.Connection, mission: UUID | None):
    application = db.execute("PRAGMA application_id").fetchone()[0]
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if application != APPLICATION_ID or version != SCHEMA_VERSION:
        raise ValueError("knowledge_schema_unsupported")
    rows = db.execute(
        "SELECT uid,kind,scope_id FROM collection WHERE singleton=1"
    ).fetchall()
    if len(rows) != 1:
        raise ValueError("knowledge_identity_differs")
    _, kind, key = rows[0]
    collection = Collection(CollectionKind(kind), UUID(key) if key else None)
    store = CollectionDatabase(collection)
    store._check_schema(db, initialize=False)
    if mission is not None and collection.scope_id not in (None, mission):
        return
    for identifier, sha, imported, approved, superseded, size in db.execute(
        "SELECT v.id, v.original_sha256, v.imported_at, v.approved_at, "
        "v.superseded_at, length(o.content) "
        "FROM version v LEFT JOIN original o ON v.original_sha256=o.sha256"
    ):
        yield (
            collection,
            sha256_id(identifier),
            sha256_id(sha),
            imported,
            approved,
            superseded,
            size,
        )
