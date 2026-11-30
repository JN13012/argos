"""Compare whole-file restoration and a read-only SQLite-per-mission pilot."""

import argparse
import json
import resource
import sqlite3
from contextlib import closing
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, process_time
from uuid import NAMESPACE_URL, UUID, uuid5

from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.review.snapshot import mission_snapshot
from argos.backend.attack.web.evidence_index import evidence_index
from argos.backend.attack.web.exploration import summary
from argos.backend.attack.web.report_coverage import coverage_export
from argos.backend.attack.web.reporting import findings_export
from argos.backend.attack.web.store import WebStore
from argos.backend.core.lifecycle.archive import Request, capture, verify
from argos.backend.core.observability.journal import ArchiveGrant

from .audit import CATALOG, LABS, read_json, verify_archive
from .observability import federated, historical

_MISSION = "mission_id = :mission"
_JOB = "SELECT id FROM pentest_jobs WHERE " + _MISSION
_HTTP = "SELECT id FROM web_http_requests WHERE " + _MISSION
_DISCOVERY = "SELECT id FROM web_discovery_runs WHERE " + _MISSION
_NAVIGATION = "SELECT id FROM web_browser_navigations WHERE " + _MISSION
_REDIRECT = f"SELECT id FROM web_redirect_checks WHERE run_id IN ({_DISCOVERY})"
_RECON = (
    "CASE WHEN json_valid(payload) THEN json_extract(payload, '$.mission_id') "
    "END=:mission"
)

# Children come first. Shared schema versions and historical refusal cutoffs
# are carried intact, as are original sequence and evidence identifiers.
_FILTERS = {
    "pentest_job_events": f"{_MISSION} AND job_id IN ({_JOB})",
    "pentest_scan_evidence": f"{_MISSION} AND job_id IN ({_JOB})",
    "pentest_job_isolation": f"job_id IN ({_JOB})",
    "pentest_job_owners": f"job_id IN ({_JOB})",
    "pentest_job_recovery": f"job_id IN ({_JOB})",
    "web_browser_resources": (
        f"navigation_id IN ({_NAVIGATION}) AND request_id IN ({_HTTP})"
    ),
    "web_browser_navigations": _MISSION,
    "web_discovery_captures": f"request_id IN ({_HTTP})",
    "web_redirect_steps": f"check_id IN ({_REDIRECT}) AND request_id IN ({_HTTP})",
    "web_redirect_checks": f"run_id IN ({_DISCOVERY})",
    "web_discovery_routes": f"run_id IN ({_DISCOVERY})",
    "web_discovery_runs": _MISSION,
    "web_http_events": f"request_id IN ({_HTTP})",
    "web_http_coverage": f"request_id IN ({_HTTP})",
    "web_http_evidence": f"request_id IN ({_HTTP})",
    "web_http_tickets": f"request_id IN ({_HTTP})",
    "web_http_measurements": f"{_MISSION} AND request_id IN ({_HTTP})",
    "web_http_denials": _MISSION,
    "web_http_origins": _MISSION,
    "web_http_sessions": _MISSION,
    "web_http_requests": _MISSION,
    "recon_revisions": _MISSION,
    "recon_revision_heads": _MISSION,
    "recon_runs": _RECON,
    "pentest_jobs": _MISSION,
    "pentest_decisions": _MISSION,
    "pentest_actions": _MISSION,
    "pentest_approvals": _MISSION,
    "pentest_scope": _MISSION,
    "pentest_web_config": _MISSION,
    "pentest_missions": "id = :mission",
}
_SHARED = {
    "web_browser_version",
    "web_http_version",
    "web_http_denial_retention",
    "sqlite_sequence",
}
_JOINS = (
    ("pentest_job_events", _MISSION, f"job_id IN ({_JOB})"),
    ("pentest_scan_evidence", _MISSION, f"job_id IN ({_JOB})"),
    ("web_http_measurements", _MISSION, f"request_id IN ({_HTTP})"),
    (
        "web_browser_resources",
        f"navigation_id IN ({_NAVIGATION})",
        f"request_id IN ({_HTTP})",
    ),
    ("web_redirect_steps", f"check_id IN ({_REDIRECT})", f"request_id IN ({_HTTP})"),
    (
        "recon_revisions",
        _MISSION,
        f"run_id IN (SELECT id FROM recon_runs WHERE {_RECON})",
    ),
    (
        "recon_revision_heads",
        _MISSION,
        f"run_id IN (SELECT id FROM recon_runs WHERE {_RECON})",
    ),
)


class CrossMissionDependency(ValueError):
    """The current owner reader needs a run from another mission."""


def build(source: Path, destination: Path, mission: UUID) -> None:
    """Build one ephemeral pilot database from a restored, pinned copy."""
    if source.stat().st_size > 64 * 1024**2 or destination.exists():
        raise ValueError("Pilot input or destination outside experimental envelope")
    parameters = {"mission": str(mission)}
    with (
        closing(
            sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)
        ) as original,
        closing(sqlite3.connect(":memory:")) as subset,
    ):
        original.backup(subset)
        subset.execute("PRAGMA trusted_schema=OFF")
        tables = {}
        for _, name, kind, *_ in subset.execute("PRAGMA table_list"):
            if name in {"sqlite_schema", "sqlite_temp_schema"}:
                continue
            if kind != "table" or name not in (_FILTERS.keys() | _SHARED):
                raise ValueError(f"Pilot schema unregistered: {name}")
            tables[name] = kind
        if subset.execute(
            "SELECT 1 FROM sqlite_schema WHERE type='trigger'"
        ).fetchone():
            raise ValueError("Pilot trigger schema unregistered")
        if "recon_runs" in tables:
            if subset.execute(
                "SELECT 1 FROM recon_runs WHERE CASE WHEN json_valid(payload) "
                "THEN json_extract(payload,'$.mission_id') IS NULL ELSE 1 END LIMIT 1"
            ).fetchone():
                raise ValueError("Pilot contains unscoped Recon rows")
            with ReconStore(":memory:", archive=subset) as owner:
                rows = subset.execute(
                    f"SELECT id FROM recon_runs WHERE {_RECON}", parameters
                )
                for (key,) in rows:
                    snapshot = owner.get(UUID(key))
                    assert UUID(snapshot["mission_id"]) == mission
                    for field in ("network_run_id", "mapping_id", "plan_id"):
                        if reference := snapshot.get(field):
                            dependency = owner.get(UUID(reference))
                            if UUID(dependency["mission_id"]) != mission:
                                raise CrossMissionDependency(field)
        for table, relation, foreign in _JOINS:
            if (
                table in tables
                and subset.execute(
                    f"SELECT 1 FROM {table} WHERE coalesce(({relation}),0) "
                    f"<> coalesce(({foreign}),0) LIMIT 1",
                    parameters,
                ).fetchone()
            ):
                raise ValueError("Pilot contains a cross-mission or detached reference")
        with subset:
            subset.execute("BEGIN")
            for table, where in _FILTERS.items():
                if table in tables:
                    subset.execute(
                        f"DELETE FROM {table} WHERE NOT coalesce(({where}),0)",
                        parameters,
                    )
            if subset.execute("SELECT id FROM pentest_missions").fetchall() != [
                (str(mission),)
            ]:
                raise ValueError("Pilot mission did not resolve uniquely")
            if subset.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Pilot foreign key closure differs")
        subset.execute("VACUUM")
        destination.touch(mode=0o600, exist_ok=False)
        with closing(sqlite3.connect(destination)) as copy:
            subset.backup(copy)
            if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Pilot integrity differs")
        destination.chmod(0o400)


def _projections(path: Path, grant: ArchiveGrant, mission: UUID) -> tuple:
    events, proofs, _ = federated(grant, mission)
    state = mission_snapshot(path, mission)
    reports = None
    with WebStore(path, readonly=True) as store:
        present = store.db.execute(
            "SELECT 1 FROM sqlite_schema WHERE name='web_discovery_runs'"
        ).fetchone()
        row = (
            store.db.execute(
                "SELECT id FROM web_discovery_runs WHERE mission_id=?", (str(mission),)
            ).fetchone()
            if present
            else None
        )
        if row:
            report = summary(store, UUID(row[0]), details=True)
            reports = (
                coverage_export(report),
                findings_export(report),
                evidence_index(report),
            )
    return events, proofs, state, reports


def _grant(path: Path, logical: UUID, scope: frozenset[UUID]) -> ArchiveGrant:
    return ArchiveGrant(path.parent, Path(path.name), logical, scope)


def run(
    source: Path, workspace: Path, encoding: str, revision: str, *, pilot: bool
) -> dict:
    manifests = read_json(CATALOG)["archives"]
    before = {key: verify_archive(source / key, pin) for key, pin in manifests.items()}
    trials = []
    for generation, suffix in (("m27", "r3"), ("m271", "r1")):
        for lab in LABS:
            relative = (
                Path(generation) / f"{lab}-contextual-{suffix}" / "missions.sqlite"
            )
            trial = read_json((source / relative).with_name("trial.json"))
            scope = frozenset(
                UUID(trial[key]) for key in ("mission_id", "network_mission_id")
            )
            logical = uuid5(
                NAMESPACE_URL, "argos/qualification/" + relative.parent.as_posix()
            )
            trials.append((relative, scope, logical))
    request = Request.parse(
        {
            "schema_version": 1,
            "kind": "restorable_package",
            "origin_revision": revision,
            "closure": "declared_complete",
            "files": [
                {"path": "source/" + str(path), "format": "sqlite", "role": "evidence"}
                for path, _, _ in trials
            ],
            "dependencies": [],
            "exclusions": [],
            "protected_ids": [],
        }
    )

    with TemporaryDirectory(prefix="format-", dir=workspace) as stage:
        scratch = Path(stage)
        costs = {}

        def measured(label, func):
            at, cpu = perf_counter(), process_time()
            result = func()
            costs[label] = {
                "wall_ms": (perf_counter() - at) * 1000,
                "cpu_ms": (process_time() - cpu) * 1000,
            }
            return result

        captured = measured(
            "capture",
            lambda: capture(scratch, {"source": source}, request, encoding=encoding),
        )
        identifier = captured["manifest_id"]
        measured("verify", lambda: verify(scratch, identifier))
        measured("restore", lambda: verify(scratch, identifier, restore_into="control"))
        measured(
            "restore_repeat", lambda: verify(scratch, identifier, restore_into="repeat")
        )
        archive_size = sum(
            path.stat().st_size
            for path in (scratch / f"package-{identifier}").rglob("*")
            if path.is_file()
        )
        original_size = sum(
            (source / relative).stat().st_size for relative, _, _ in trials
        )
        checked = events = proofs = web_reports = subset_bytes = pilot_checked = 0
        pilot_counter = {"wall_ms": 0.0, "cpu_ms": 0.0}
        catalog_rows = []
        blocked = 0
        for relative, scope, logical in trials:
            reference = source / relative
            restored = scratch / "isolated-control" / "source" / relative
            repeated = scratch / "isolated-repeat" / "source" / relative
            assert (
                reference.read_bytes() == restored.read_bytes() == repeated.read_bytes()
            )
            for mission in sorted(scope):
                a = _projections(reference, _grant(reference, logical, scope), mission)
                independent = historical(_grant(reference, logical, scope), mission)
                assert a[:2] == independent[:2]
                b = _projections(restored, _grant(restored, logical, scope), mission)
                assert a == b
                checked += 1
                events += len(b[0])
                proofs += len(b[1])
                web_reports += b[3] is not None
                if pilot:
                    pilot_root = scratch / f"pilot-{checked:02}"
                    pilot_root.mkdir(mode=0o700)
                    path = pilot_root / "mission.sqlite"
                    try:
                        measured("pilot_one", partial(build, restored, path, mission))
                    except CrossMissionDependency:
                        blocked += 1
                        assert not path.exists()
                        catalog_rows.append((str(mission), "cross_mission_dependency"))
                        continue
                    for key, value in costs.pop("pilot_one").items():
                        pilot_counter[key] += value
                    assert b == _projections(
                        path, _grant(path, logical, frozenset({mission})), mission
                    )
                    pilot_checked += 1
                    subset_bytes += path.stat().st_size
                    catalog_rows.append((str(mission), "verified"))
        catalog_bytes = 0
        if pilot:
            costs["pilot"] = pilot_counter
            catalog = scratch / "index.sqlite"
            with closing(sqlite3.connect(catalog)) as db, db:
                db.execute("CREATE TABLE missions(id TEXT PRIMARY KEY, state TEXT)")
                db.executemany("INSERT INTO missions VALUES (?,?)", catalog_rows)
                assert sorted(db.execute("SELECT id,state FROM missions")) == sorted(
                    catalog_rows
                )
            catalog_bytes = catalog.stat().st_size
        after = {
            key: verify_archive(source / key, pin) for key, pin in manifests.items()
        }
        assert before == after
        return {
            "encoding": encoding,
            "manifest_files": sum(map(len, after.values())),
            "missions": checked,
            "events": events,
            "verified_references": proofs,
            "w6_reports": web_reports,
            "pilot_missions": pilot_checked,
            "shared_bytes": original_size,
            "archive_bytes": archive_size,
            "pilot_bytes": subset_bytes,
            "pilot_blocked": blocked,
            "catalog_bytes": catalog_bytes,
            "cost": costs,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", required=True, type=Path)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--encoding", required=True, choices=("plain", "gzip"))
    parser.add_argument("--revision", required=True)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            run(
                args.archives.resolve(),
                args.workspace.resolve(),
                args.encoding,
                args.revision,
                pilot=args.pilot,
            ),
            sort_keys=True,
            indent=2,
        )
    )
