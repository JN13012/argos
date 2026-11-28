"""Measure owner writes on disposable, deterministic observations."""

import argparse
import json
import resource
import sqlite3
from pathlib import Path
from statistics import median
from time import perf_counter_ns, process_time_ns
from uuid import UUID

from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.contracts import WebRequest
from argos.backend.attack.web.store import WebStore


def denial(path, count):
    with WebStore(path) as store:
        store.initialize()
        base = path.stat().st_size
        requests = [
            WebRequest(
                UUID(int=1 + i % 2),
                "http://fixture.test/",
                request_id=UUID(int=100 + i),
            )
            for i in range(count)
        ]
        wall, cpu = perf_counter_ns(), process_time_ns()
        for request in requests:
            store.deny(request, "scope_denied")
        elapsed, processor = perf_counter_ns() - wall, process_time_ns() - cpu
        rows = list(
            store.db.execute(
                "SELECT mission_id,count(*) FROM web_http_denials "
                "GROUP BY mission_id ORDER BY mission_id"
            )
        )
    return elapsed, processor, path.stat().st_size - base, [row[1] for row in rows]


def recon(path, count):
    sqlite3.connect(path).close()
    stage = dict(tool="html", state="running")
    value = dict(
        id=str(UUID(int=1)),
        mission_id=str(UUID(int=2)),
        status="running",
        stages=[stage],
        synthetic="x" * 32768,
    )
    with ReconStore(path) as store:
        store.initialize()
        base = path.stat().st_size
        wall, cpu = perf_counter_ns(), process_time_ns()
        for i in range(count):
            stage["state"] = "running" if i % 2 == 0 else "partial"
            store.save(value)
        elapsed, processor = perf_counter_ns() - wall, process_time_ns() - cpu
        assert store.get(UUID(int=1)) == value
        has_revisions = store.db.execute(
            "SELECT 1 FROM sqlite_schema WHERE name='recon_revisions'"
        ).fetchone()
        retained = (
            store.db.execute("SELECT count(*) FROM recon_revisions").fetchone()[0]
            if has_revisions
            else None
        )
    return elapsed, processor, path.stat().st_size - base, retained


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("scenario", choices=("denial", "recon"))
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.count < 1 or args.repeats < 1:
        parser.error("Positive count and repetitions are required")
    args.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    operation = denial if args.scenario == "denial" else recon
    samples = []
    for index in range(args.repeats):
        path = args.directory / f"{args.scenario}-{args.count}-{index}.sqlite"
        if path.exists():
            parser.error("Use a new private directory for each series")
        samples.append(operation(path, args.count))
    print(
        json.dumps(
            dict(
                scenario=args.scenario,
                count=args.count,
                repeats=args.repeats,
                wall_median_ms=median(s[0] for s in samples) / 1e6,
                cpu_median_ms=median(s[1] for s in samples) / 1e6,
                growth_median_bytes=median(s[2] for s in samples),
                peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                samples=samples,
                retained=samples[-1][3],
            )
        )
    )


if __name__ == "__main__":
    main()
