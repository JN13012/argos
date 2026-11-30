"""Bounded metadata from the consultative chains, without their private payloads."""

import os
import sqlite3
from itertools import groupby
from pathlib import Path
from uuid import UUID

from .journal import VERSION as DECISION_VERSION
from .journal import _read_chain as read_decisions
from .memory import VERSION as MEMORY_VERSION
from .memory import MemoryEngine
from .workflow import VERSION as REVIEW_VERSION
from .workflow import _chain as read_reviews


def memory_metadata(db: sqlite3.Connection, path: Path, mission: UUID | None):
    rows = db.execute(
        "SELECT version,uid,mission_id,sha256 FROM memory_head WHERE id=1"
    ).fetchall()
    if len(rows) != 1:
        raise ValueError("memory_head_invalid")
    version, uid, key, head = rows[0]
    owner = UUID(key)
    if mission is not None and owner != mission:
        raise ValueError("memory_scope_differs")
    if (
        version != MEMORY_VERSION
        or uid != os.geteuid()
        or path.name != f"{owner}.sqlite"
    ):
        raise ValueError("memory_identity_differs")
    original_factory = db.row_factory
    db.row_factory = None
    try:
        events, _, captures, _, _ = MemoryEngine.read_chain(db, uid, str(owner))
    finally:
        db.row_factory = original_factory
    return owner, head, events[-1].get("recorded_at") if events else None, captures


def journal_metadata(db: sqlite3.Connection, has_workflow: bool, mission: UUID | None):
    original_factory = db.row_factory
    db.row_factory = None
    try:
        decisions, decision_head = read_decisions(db)
        reviews, review_head = read_reviews(db) if has_workflow else ([], None)
    finally:
        db.row_factory = original_factory
    for entry in decisions:
        if mission is None or entry["mission"]["id"] == str(mission):
            yield DECISION_VERSION, [entry], decision_head
    for _, group in groupby(
        sorted(reviews, key=lambda event: event["review_id"]),
        key=lambda event: event["review_id"],
    ):
        history = list(group)
        if history[0]["kind"] != "created":
            raise ValueError("review_creation_missing")
        if mission is None or history[0]["data"]["mission_id"] == str(mission):
            yield REVIEW_VERSION, history, review_head
