"""Recheck stored V2 restitutions and historical absence after isolated restore."""

import argparse
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from argos.backend.attack.review.context_v2 import ReviewContextV2
from argos.backend.attack.review.workflow import read_workflow
from argos.backend.attack.review.workflow_v2 import read_restitution
from argos.backend.attack.web.receipts import WebIntegrityError
from argos.backend.core.lifecycle.archive import Request, capture, verify

_JOURNALS = ("review.sqlite", "unavailable-v1.sqlite", "unavailable-v2.sqlite")


def _hash(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def _reader(database: Path, journal: Path) -> dict:
    results = {}
    with closing(sqlite3.connect(journal.as_uri() + "?mode=ro", uri=True)) as db:
        for (key,) in db.execute(
            "SELECT DISTINCT review_id FROM review_events ORDER BY review_id"
        ):
            rid = UUID(key)
            snapshot = read_workflow(journal, rid)
            context = ReviewContextV2(
                database=database, mission_id=UUID(snapshot["mission_id"])
            )
            try:
                results[key] = read_restitution(journal, rid, context)
            except WebIntegrityError:
                results[key] = {"error": "source_evidence_inconsistent"}
    return results


def run(
    database: Path, journals: tuple[Path, ...], workspace: Path, revision: str
) -> dict:
    files = (database, *journals)
    if len(files) != len(set(files)):
        raise ValueError("Review fixture path collision")
    directories = dict.fromkeys(path.parent for path in files)
    aliases = {path: f"source{index}" for index, path in enumerate(directories)}
    names = {path: f"{aliases[path.parent]}/{path.name}" for path in files}
    before = {file: _hash(file) for file in files}
    declaration = Request.parse(
        {
            "schema_version": 1,
            "kind": "restorable_package",
            "origin_revision": revision,
            "closure": "declared_complete",
            "exclusions": [],
            "protected_ids": [],
            "files": [
                {
                    "path": names[file],
                    "format": "sqlite",
                    "role": "evidence" if file == database else "journal",
                }
                for file in files
            ],
            "dependencies": [
                {
                    "source": names[journal],
                    "destination": names[database],
                    "kind": "review_snapshot",
                    "expected_sha256": before[database],
                }
                for journal in journals
            ],
        }
    )
    tally = Counter()
    with TemporaryDirectory(dir=workspace, prefix="review-") as stage:
        sandbox = Path(stage)
        roots = {alias: root for root, alias in aliases.items()}
        identifier = capture(sandbox, roots, declaration, encoding="plain")[
            "manifest_id"
        ]
        outputs = tuple(sandbox / f"isolated-{label}" for label in ("first", "repeat"))
        for label in ("first", "repeat"):
            verify(sandbox, identifier, restore_into=label)
        for file in files:
            assert all(_hash(copy / names[file]) == before[file] for copy in outputs)
        for journal in journals:
            results = _reader(database, journal)
            for copy in outputs:
                assert results == _reader(copy / names[database], copy / names[journal])
            tally.update(
                item.get("error", "restitution_verified") for item in results.values()
            )
    assert before == {file: _hash(file) for file in files}
    return dict(sorted(tally.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--source", type=Path, help="Existing robustness fixture")
    sources.add_argument("--database", type=Path)
    parser.add_argument("--journal", action="append", type=Path)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    if args.source and not args.journal:
        root = args.source.resolve()
        database = root / "missions.sqlite"
        journals = tuple(root / name for name in _JOURNALS)
    elif args.database and args.journal:
        database = args.database.resolve()
        journals = tuple(item.resolve() for item in args.journal)
    else:
        parser.error("Use a robustness fixture or a database with its journals")
    print(json.dumps(run(database, journals, args.workspace.resolve(), args.revision)))
