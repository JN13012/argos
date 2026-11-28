"""Offline comparison of identical federated JSON pages and read-side profiling."""

import argparse
import cProfile
import json
import os
import resource
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter_ns, process_time_ns
from types import CodeType
from uuid import NAMESPACE_URL, UUID, uuid5

from argos.backend.core.decision_audit import DecisionAudit
from argos.backend.core.observability import journal
from argos.backend.core.observability.contracts import (
    Availability,
    Event,
    Reference,
    Scope,
    Stage,
)
from argos.backend.core.observability.journal import ArchiveGrant, Cursor, read_page
from argos.backend.core.observability.reporting import page_view

from .audit import CATALOG, LABS, read_json, verify_archive
from .audit import sha256 as file_sha256
from .observability import STREAMS, federated, historical

LIMIT = 256
MISSION = UUID(int=1)
START = datetime(2026, 1, 1, tzinfo=UTC)


def historical_work(root: Path, *, verify: bool = False):
    if verify:
        for name, pin in read_json(CATALOG)["archives"].items():
            verify_archive(root / name, pin)
    for version, suffix in (("m27", "r3"), ("m271", "r1")):
        for name in LABS:
            label = f"{version}/{name}-contextual-{suffix}"
            directory = root / label
            trial = read_json(directory / "trial.json")
            ids = frozenset(
                UUID(trial[k]) for k in ("mission_id", "network_mission_id")
            )
            grant = ArchiveGrant(
                directory,
                Path("missions.sqlite"),
                uuid5(NAMESPACE_URL, "argos/qualification/" + label),
                ids,
            )
            for mission in sorted(ids):
                yield grant, mission


def synthetic_work(root: Path, size: int):
    path = root / f"policy-{size}.sqlite"
    if not path.exists():
        with DecisionAudit(path), closing(sqlite3.connect(path)) as db, db:
            db.executemany(
                "INSERT INTO pentest_decisions VALUES (?,?,?,?,?,?,?)",
                (
                    (
                        str(UUID(int=i + 2)),
                        str(MISSION),
                        "192.0.2.1",
                        "synthetic",
                        i % 2,
                        "synthetic-canary",
                        (START + timedelta(seconds=i)).isoformat(),
                    )
                    for i in range(size)
                ),
            )
        path.chmod(0o600)
    grant = ArchiveGrant(root, Path(path.name), UUID(int=2), frozenset({MISSION}))
    return grant, MISSION


def synthetic_cursor(grant: ArchiveGrant, page: int) -> Cursor | None:
    if page == 0:
        return None
    offset = page * LIMIT
    scope = Scope(grant.archive_id, MISSION)
    event = Event(
        "policy.decision",
        "pentest.policy",
        Reference(
            "pentest.policy_decision",
            scope,
            UUID(int=offset + 1),
            Availability.RECORDED,
        ),
        START + timedelta(seconds=offset - 1),
        Stage.POLICY,
        "allowed",
    )
    return Cursor(
        scope,
        tuple(sorted(s.name for s in STREAMS)),
        *event.order_key(),
    )


def separate_pages(grant, mission, *, after=None):
    while True:
        page = read_page(grant, mission, STREAMS, limit=LIMIT, after=after)
        yield page
        after = page.next_cursor
        if after is None:
            return


def export_page(page):
    return json.dumps(page_view(page), separators=(",", ":")).encode()


def workload(work, mode, operation, middle, *, max_pages=None, delivery=None):
    checksum = sha256()
    count = 0
    for grant, mission in work:
        if operation == "common":
            observed, proofs, _ = (
                historical(grant, mission)
                if mode == "separate"
                else federated(grant, mission, export=False)
            )
            count += len(observed)
            checksum.update(
                json.dumps(
                    [sorted(observed.items()), sorted(proofs)], separators=(",", ":")
                ).encode()
            )
            continue
        if operation == "complete" and mode == "traversal":
            pages = journal.iter_pages(grant, mission, STREAMS, limit=LIMIT)
        elif operation == "complete":
            pages = separate_pages(grant, mission, after=middle)
        else:
            pages = (read_page(grant, mission, STREAMS, limit=LIMIT, after=middle),)
        iterator = iter(pages)
        number = 0
        while max_pages is None or number < max_pages:
            sampled = delivery is not None and number in delivery
            if sampled:
                wall, cpu = perf_counter_ns(), process_time_ns()
            page = next(iterator, None)
            if page is None:
                break
            count += len(page.events)
            checksum.update(export_page(page))
            if sampled and delivery is not None:
                delivery[number].append(
                    ((perf_counter_ns() - wall) / 1e6, (process_time_ns() - cpu) / 1e6)
                )
            number += 1
    return count, checksum.hexdigest()


def cache_hint(work, cache):
    for grant, _ in work:
        with (grant.root / grant.relative_database).open("rb") as source:
            if cache == "cold":
                os.posix_fadvise(source.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            else:
                while source.read(1024 * 1024):
                    pass


def profile(work, mode, operation, middle, timer):
    profiler = cProfile.Profile(timer=timer, timeunit=1e-9)
    profiler.runcall(workload, work, mode, operation, middle)
    result = []
    for entry in profiler.getstats():
        code = entry.code
        location = (
            (code.co_filename, code.co_firstlineno, code.co_name)
            if isinstance(code, CodeType)
            else ("~", 0, code)
        )
        result.append((*location, entry.callcount, entry.inlinetime, entry.totaltime))
    return sorted(result, key=lambda row: -row[4])


def query_counts(work, mode, operation, middle):
    from unittest.mock import patch

    connect = sqlite3.connect
    counts = Counter()
    cost = Counter()

    def timed(stage, call, *args):
        wall, cpu = perf_counter_ns(), process_time_ns()
        try:
            return call(*args)
        finally:
            cost[f"{stage}_cpu_ns"] += process_time_ns() - cpu
            cost[f"{stage}_wall_ns"] += perf_counter_ns() - wall

    class CursorProbe(sqlite3.Cursor):
        def execute(self, sql, parameters=(), /):
            counts[sql.split()[0]] += 1
            return timed("sqlite", super().execute, sql, parameters)

        def __next__(self):
            return timed("sqlite", super().__next__)

        def fetchone(self):
            return timed("sqlite", super().fetchone)

        def fetchall(self):
            return timed("sqlite", super().fetchall)

    class ConnectionProbe(sqlite3.Connection):
        def execute(self, sql, parameters=(), /):
            return self.cursor(factory=CursorProbe).execute(sql, parameters)

        def close(self):
            return timed("close", super().close)

    def traced(*args, **kwargs):
        counts["connections"] += 1
        return timed(
            "connect", lambda: connect(*args, **kwargs, factory=ConnectionProbe)
        )

    with patch.object(sqlite3, "connect", traced):
        workload(work, mode, operation, middle)
    return dict(counts=counts, cost_ns=cost)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    corpus = parser.add_mutually_exclusive_group(required=True)
    corpus.add_argument("--archives", type=Path)
    corpus.add_argument("--synthetic", type=Path)
    parser.add_argument("--size", type=int, choices=(1000, 10000, 100000))
    parser.add_argument("--mode", choices=("separate", "traversal"), required=True)
    parser.add_argument(
        "--operation", choices=("first", "middle", "complete", "common"), required=True
    )
    parser.add_argument("--cache", choices=("cold", "warm"), default="warm")
    parser.add_argument("--repeats", type=int, default=30)
    parser.add_argument("--max-pages", type=int)
    parser.add_argument("--start-page", type=int, default=0)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1 or (args.max_pages is not None and args.max_pages < 1):
        parser.error("Repetitions and page limit must be positive")
    if args.max_pages is not None and (args.operation != "complete" or args.profile):
        parser.error("A bounded traversal requires complete mode without profiling")
    if args.synthetic and (args.size is None or args.operation == "common"):
        parser.error("Synthetic mode requires a size and a page operation")
    if args.start_page and (
        args.operation != "complete"
        or args.mode != "separate"
        or not args.synthetic
        or not 0 <= args.start_page < ceil(args.size / LIMIT)
    ):
        parser.error(
            "A start page requires a valid page number in a synthetic C.1 traversal"
        )
    middle = None
    fixture = None
    fixture_digest = None
    if args.synthetic:
        grant, mission = synthetic_work(args.synthetic.resolve(), args.size)
        if args.operation == "middle":
            middle = synthetic_cursor(grant, args.size // (2 * LIMIT))
        elif args.start_page:
            middle = synthetic_cursor(grant, args.start_page)
        work = [(grant, mission)]
        fixture = grant.root / grant.relative_database
        fixture_digest = file_sha256(fixture)
    else:
        work = list(historical_work(args.archives.resolve(), verify=args.verify))
    if args.operation == "middle" and middle is None:
        parser.error("Middle page requires a synthetic mission")
    walls, cpus = [], []
    checks = set()
    delivery = (
        {0: [], args.size // (2 * LIMIT): []}
        if args.size and args.operation == "complete"
        else None
    )
    for _ in range(args.repeats):
        cache_hint(work, args.cache)
        wall, cpu = perf_counter_ns(), process_time_ns()
        checks.add(
            workload(
                work,
                args.mode,
                args.operation,
                middle,
                max_pages=args.max_pages,
                delivery=delivery,
            )
        )
        cpus.append((process_time_ns() - cpu) / 1e6)
        walls.append((perf_counter_ns() - wall) / 1e6)
    (check,) = checks
    result = dict(
        mode=args.mode,
        operation=args.operation,
        cache=args.cache,
        max_pages=args.max_pages,
        start_page=args.start_page,
        size=args.size,
        events=check[0],
        signature=check[1],
        wall_ms=walls,
        cpu_ms=cpus,
        wall_median_ms=median(walls),
        cpu_median_ms=median(cpus),
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    if args.repeats >= 30:
        position = ceil(0.95 * args.repeats) - 1
        result.update(
            wall_p95_ms=sorted(walls)[position], cpu_p95_ms=sorted(cpus)[position]
        )
    if args.profile:
        result["profile_cpu"] = profile(
            work, args.mode, args.operation, middle, process_time_ns
        )
        result["profile_wall"] = profile(
            work, args.mode, args.operation, middle, perf_counter_ns
        )
        result["queries"] = query_counts(work, args.mode, args.operation, middle)
    if delivery is not None:
        result["delivery_ms"] = delivery
    if args.archives and args.verify:
        list(historical_work(args.archives.resolve(), verify=True))
    if fixture is not None and fixture_digest != file_sha256(fixture):
        raise ValueError("Synthetic fixture changed during qualification")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
