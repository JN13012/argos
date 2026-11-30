"""Repeatable measurements on inert fixtures, without launches or mission replay."""

import argparse
import json
import os
import resource
import sqlite3
import subprocess
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from hashlib import file_digest
from math import ceil, comb
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import perf_counter, process_time
from uuid import UUID

from argos.backend.attack.web.observability import WEB
from argos.backend.attack.web.store import WebStore
from argos.backend.core.lifecycle import archive
from argos.backend.core.lifecycle.inventory import inspect
from argos.backend.core.lifecycle.policy import instant, simulate, verify_plan
from argos.backend.core.observability.journal import ArchiveGrant, read_page
from argos.backend.core.observability.metrics import SupervisionSpan
from argos.backend.lifecycle import read_inventory


def distribution(samples):
    values = sorted(samples)
    n = len(values)
    rank = ceil(0.95 * n)
    mass = [comb(n, k) * 0.95**k * 0.05 ** (n - k) for k in range(n + 1)]
    cumulative = 0.0
    lower, upper = 0, n + 1
    for k, probability in enumerate(mass):
        cumulative += probability
        if cumulative <= 0.05:
            lower = k + 1
        if cumulative >= 0.95:
            upper = k + 1
            break
    return {
        "n": n,
        "median": median(values),
        "p95_rank": rank,
        "p95": values[rank - 1],
        "range": [values[0], values[-1]],
        "order_ranks_90": [lower, upper],
        "order_interval_90": [
            values[lower - 1] if lower else None,
            values[upper - 1] if upper <= n else None,
        ],
    }


def summarize(samples):
    result = {}
    for label, rows in samples.items():
        result[label] = {
            "trials": len(rows),
            "failures": sum("error" in row for row in rows),
            "timeouts": sum(row.get("error") == "TimeoutError" for row in rows),
            "samples": rows,
        }
        for key in ("wall_ms", "cpu_ms", "user_ms", "system_ms"):
            series = [row[key] for row in rows if key in row and "error" not in row]
            if series:
                result[label][key] = distribution(series)
    return result


def _usage():
    return resource.getrusage(resource.RUSAGE_SELF)


def _time(action):
    before = _usage()
    wall, cpu = perf_counter(), process_time()
    callback = action()
    elapsed = (perf_counter() - wall) * 1000
    processor = (process_time() - cpu) * 1000
    after = _usage()
    return {
        "wall_ms": elapsed,
        "cpu_ms": processor,
        "user_ms": (after.ru_utime - before.ru_utime) * 1000,
        "system_ms": (after.ru_stime - before.ru_stime) * 1000,
        "rss_process_peak_kib": after.ru_maxrss,
        **callback,
    }


def _record(samples, label, action):
    try:
        row = _time(action)
    except (ValueError, OSError, sqlite3.Error, TimeoutError) as error:
        row = {"error": type(error).__name__}
    samples.setdefault(label, []).append(row)


def _watch_fd(stop, peak):
    while not stop.is_set():
        peak[0] = max(peak[0], len(os.listdir("/proc/self/fd")) - 1)
        stop.wait(0.01)


def _measure_fds(workload, *args):
    stop = Event()
    peak = [0]
    watcher = Thread(target=_watch_fd, args=(stop, peak), daemon=True)
    watcher.start()
    try:
        return {**workload(*args), "peak_fd_sampled": peak[0]}
    finally:
        stop.set()
        watcher.join()


_WRITER = """
import json, sys
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
sys.path.insert(0, sys.argv[1])
from benchmarks.recon_v2.observability_persistence import recon
from argos.backend.attack.recon.store import ReconStore
for line in sys.stdin:
    work = Path(json.loads(line))
    a = getrusage(RUSAGE_SELF)
    wall,cpu,growth,retained = recon(work, 120)
    b = getrusage(RUSAGE_SELF)
    if retained is not None:
        from uuid import UUID
        with ReconStore(work, readonly=True) as store:
            assert len(list(store.revisions(UUID(int=2)))) == retained == 120
    print(json.dumps(dict(wall_ms=wall / 1e6,cpu_ms=cpu / 1e6,
                          user_ms=(b.ru_utime-a.ru_utime)*1000,
                          system_ms=(b.ru_stime-a.ru_stime)*1000,
                          growth_bytes=growth,retained=retained,
                          rss_process_peak_kib=b.ru_maxrss)),flush=True)
"""


def writers(workspace, baseline, legacy, repeats):
    arms = {"baseline": baseline, "candidate": Path.cwd(), "pre_c2": legacy}
    samples = {arm: [] for arm in arms}
    with TemporaryDirectory(dir=workspace) as name, ExitStack() as stack:
        children = {}
        for key, tree in arms.items():
            child = stack.enter_context(
                subprocess.Popen(
                    [sys.executable, "-B", "-c", _WRITER, str(tree)],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    text=True,
                )
            )
            assert child.stdin is not None
            stack.callback(child.stdin.close)
            children[key] = child
        order = list(arms)
        for index in range(repeats):
            for arm in order:
                child = children[arm]
                assert child.stdin is not None and child.stdout is not None
                path = Path(name) / f"{index}-{arm}.sqlite"
                child.stdin.write(json.dumps(str(path)) + "\n")
                child.stdin.flush()
                samples[arm].append(json.loads(child.stdout.readline()))
                path.unlink()
            order = [*order[1:], order[0]]
    span = SupervisionSpan(observes_wait=True)
    child = os.posix_spawn(
        sys.executable,
        [
            sys.executable,
            "-B",
            "-c",
            "import time; memory=bytearray(8*1024**2); "
            "time.sleep(0.02); sum(range(500000))",
        ],
        os.environ,
    )
    _, status, desc = span.wait(lambda _: os.wait4(child, 0), 1.0)
    assert os.waitstatus_to_exitcode(status) == 0
    return {
        "series": summarize(samples),
        "native_fixture": {
            "scope": "direct_child_wait4",
            "user_us": round(desc.ru_utime * 1e6),
            "system_us": round(desc.ru_stime * 1e6),
            "child_peak_kib": desc.ru_maxrss,
            "supervisor": vars(span.sample()),
            "mission_process_tree": None,
        },
    }


def _mission_text(index):
    return str(UUID(int=index))


def _fixture(root, name, missions, refs):
    path = root / name
    registry = [
        (_mission_text(i), "synthetic-canary", "offline", "2030-01-01", "completed")
        for i in range(1, missions + 1)
    ]
    with WebStore(path) as store:
        store.initialize()
        db = store.db
        with db:
            db.execute(
                "CREATE TABLE pentest_missions(id TEXT PRIMARY KEY,title TEXT,"
                "authorization_reference TEXT,expires_at TEXT,state TEXT)"
            )
            db.executemany("INSERT INTO pentest_missions VALUES(?,?,?,?,?)", registry)
            db.executemany(
                "INSERT INTO web_http_denials(request_id,mission_id,code,recorded_at) "
                "VALUES(?,?,?,?)",
                (
                    (
                        _mission_text(j + 1000000),
                        registry[j // refs][0],
                        "scope_denied",
                        "2026-01-01T00:00:00+00:00",
                    )
                    for j in range(missions * refs)
                ),
            )
    path.chmod(0o600)
    return path


def _signature(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def _advise_cold(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOATIME)
    try:
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    finally:
        os.close(fd)


def _read_identities(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        result = db.execute(
            "SELECT id FROM pentest_missions ORDER BY id LIMIT 100"
        ).fetchall()
    return {"items": len(result)}


def _reader(grant, ids, page_limit, cursor=None):
    count, ids_seen = 0, set()
    for key in ids:
        page = read_page(grant, key, (WEB,), limit=page_limit, after=cursor)
        assert all(event.source.scope.mission_id == key for event in page.events)
        ids_seen.update(event.source.key for event in page.events)
        count += len(page.events)
    assert count == len(ids_seen)
    return {"items": count}


def _private_folder(root, name):
    path = root / name
    path.mkdir(mode=0o700)
    return path


def _request(path):
    return archive.Request.parse(
        {
            "schema_version": 1,
            "kind": "restorable_package",
            "origin_revision": "1" * 40,
            "closure": "declared_complete",
            "files": [
                {"path": f"source/{path.name}", "format": "sqlite", "role": "evidence"}
            ],
            "dependencies": [],
            "exclusions": [],
            "protected_ids": [],
        }
    )


def _archive_cycle(source, path, work, encoding):
    samples = {}
    original = _signature(path)

    def updated(label, action: Callable):
        result = []

        def run():
            result.append(action())
            return {}

        row = _time(run)
        row["workspace_allocated_bytes_after"] = sum(
            file.stat().st_blocks * 512 for file in work.rglob("*") if file.is_file()
        )
        samples[label] = row
        return result[0]

    identifier = updated(
        "capture",
        lambda: archive.capture(
            work, {"source": source}, _request(path), encoding=encoding
        ),
    )["manifest_id"]
    updated("verify", lambda: archive.verify(work, identifier))
    updated(
        "restore",
        lambda: archive.verify(work, identifier, restore_into="qualification"),
    )
    copy = work / "isolated-qualification" / "source" / path.name
    assert original == _signature(copy) == _signature(path)
    captured = sum(
        f.stat().st_size
        for f in (work / ("package-" + identifier)).rglob("*")
        if f.is_file()
    )
    return {
        "phases": samples,
        "source_bytes": path.stat().st_size,
        "archive_bytes": captured,
        "payload_peak_bound_bytes": captured + path.stat().st_size,
    }


def scale(workspace, repeats):
    with TemporaryDirectory(dir=workspace, prefix="scale-") as name:
        root = Path(name)
        source = _private_folder(root, "source")
        big = _fixture(source, "million.sqlite", 10000, 100)
        heavy = _fixture(source, "one.sqlite", 1, 100000)
        catalog = _fixture(source, "catalog.sqlite", 10000, 0)
        ids = tuple(UUID(int=i) for i in range(1, 101))
        grants = {
            path: ArchiveGrant(source, Path(path.name), UUID(int=i), frozenset(ids))
            for i, path in enumerate((big, heavy), 2)
        }
        heavy_page = read_page(grants[heavy], ids[0], (WEB,), limit=100)
        assert heavy_page.next_cursor
        first_ids = {event.source.key for event in heavy_page.events}
        second = read_page(
            grants[heavy], ids[0], (WEB,), limit=100, after=heavy_page.next_cursor
        )
        assert first_ids.isdisjoint(event.source.key for event in second.events)
        hashes = [_signature(path) for path in (big, heavy, catalog)]
        for path, expected in ((big, 1000000), (heavy, 100000)):
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
                assert (
                    db.execute("SELECT count(*) FROM web_http_denials").fetchone()[0]
                    == expected
                )

        def concurrent():
            with ThreadPoolExecutor(max_workers=2) as pool:
                operations = [
                    pool.submit(_reader, grants[big], selected, 100)
                    for selected in (ids[:50], ids[50:])
                ]
                return {"items": sum(future.result()["items"] for future in operations)}

        def catalog_json():
            snapshot = inspect(source, read_inventory, selected=(Path(catalog.name),))
            inventory = snapshot.document()
            plan = simulate(snapshot, instant("2026-11-30T00:00:00Z"))
            assert len(inventory["entries"]) == 10001 and verify_plan(plan)
            body = json.dumps(plan, ensure_ascii=True, sort_keys=True).encode()
            assert verify_plan(json.loads(body))
            return {
                "inventory_bytes": len(json.dumps(inventory).encode()),
                "plan_bytes": len(body),
            }

        cases = {
            "catalog_warm": lambda: _read_identities(big),
            "catalog_cold_hint": lambda: (_advise_cold(big), _read_identities(big))[1],
            "owner_100_warm": lambda: _reader(grants[big], ids, 100),
            "owner_100_cold_hint": lambda: (
                _advise_cold(big),
                _reader(grants[big], ids, 100),
            )[1],
            "heavy_first_warm": lambda: _reader(grants[heavy], ids[:1], 100),
            "heavy_first_cold_hint": lambda: (
                _advise_cold(heavy),
                _reader(grants[heavy], ids[:1], 100),
            )[1],
            "heavy_next_warm": lambda: _reader(
                grants[heavy], ids[:1], 100, heavy_page.next_cursor
            ),
            "concurrent_two": concurrent,
            "inventory_plan_json": catalog_json,
        }
        samples = {}
        for i in range(repeats):
            order = list(cases)
            order = order[i % len(order) :] + order[: i % len(order)]
            for label in order:
                _record(samples, label, cases[label])
        limited = inspect(source, read_inventory, selected=(Path(big.name),))
        assert any(entry.verification == "read_limit" for entry in limited.entries)
        work = _private_folder(root, "archive")
        with closing(sqlite3.connect(big)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            active_reader = _reader(grants[big], ids[:1], 100)
            try:
                archive.capture(
                    work, {"source": source}, _request(big), encoding="plain"
                )
            except archive.Unavailable as error:
                assert str(error) == "sqlite_active"
            else:
                raise AssertionError("Active writer bypass")
            writer.rollback()
        oversized = _archive_cycle(source, big, work, "plain")
        assert hashes == [_signature(path) for path in (big, heavy, catalog)]
        return {
            "series": summarize(samples),
            "missions": 10000,
            "references": 1000000,
            "heavy_references": 100000,
            "active_reader": active_reader,
            "main_bytes": big.stat().st_size,
            "heavy_bytes": heavy.stat().st_size,
            "large_archive": oversized,
            "inventory_oversize": "read_limit",
        }


def contention(workspace, repeats):
    with TemporaryDirectory(dir=workspace, prefix="contention-") as name:
        root = Path(name)
        source = _private_folder(root, "source")
        database = _fixture(source, "fixture.sqlite", 2, 100)
        digest = _signature(database)
        work = _private_folder(root, "archive")
        key = UUID(int=1)
        grant = ArchiveGrant(source, Path(database.name), UUID(int=2), frozenset({key}))

        def attempt():
            with closing(sqlite3.connect(database)) as writer:
                writer.execute("BEGIN IMMEDIATE")
                with ThreadPoolExecutor(max_workers=2) as executor:
                    reader = executor.submit(_reader, grant, (key,), 100)
                    try:
                        archive.capture(
                            work,
                            {"source": source},
                            _request(database),
                            encoding="plain",
                        )
                    except archive.Unavailable as error:
                        assert str(error) == "sqlite_active"
                    else:
                        raise AssertionError("Capture unexpectedly admitted a writer")
                    result = reader.result(timeout=5)
                writer.rollback()
                return {**result, "capture_blocked": 1}

        records = {}
        for _ in range(repeats):
            _record(records, "writer_and_read", attempt)
        assert not list(work.glob("package-*")) and _signature(database) == digest
        return {"series": summarize(records)}


def formats(workspace, repeats):
    with TemporaryDirectory(dir=workspace, prefix="durable-") as name:
        root = Path(name)
        source = _private_folder(root, "source")
        target = source / "fixture.sqlite"
        generator = Random(8331)
        with closing(sqlite3.connect(target)) as db, db:
            db.execute("CREATE TABLE fixture(id INTEGER PRIMARY KEY,payload BLOB)")
            db.executemany(
                "INSERT INTO fixture(payload) VALUES(?)",
                ((bytes(32768) + generator.randbytes(32768),) for _ in range(120)),
            )
        target.chmod(0o600)
        samples = {}
        copies = {}
        for index in range(repeats):
            for encoding in ("plain", "gzip") if index % 2 == 0 else ("gzip", "plain"):
                with TemporaryDirectory(dir=root) as stage:
                    try:
                        output = _archive_cycle(source, target, Path(stage), encoding)
                    except (OSError, ValueError, sqlite3.Error) as error:
                        for phase in ("capture", "verify", "restore"):
                            samples.setdefault(f"{encoding}_{phase}", []).append(
                                {"error": type(error).__name__}
                            )
                        continue
                    copies[encoding] = {
                        key: v for key, v in output.items() if key != "phases"
                    }
                    for label, sample in output["phases"].items():
                        samples.setdefault(f"{encoding}_{label}", []).append(sample)
        return {"series": summarize(samples), "copies": copies}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "scenario", choices=("writers", "scale", "formats", "contention")
    )
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--legacy", type=Path)
    options = parser.parse_args()
    if options.repeats < 1:
        parser.error("Positive repeats required")
    work = options.workspace.resolve()
    if options.scenario == "writers":
        if not options.baseline or not options.legacy:
            parser.error("Provide both independent writer trees")
        result = _measure_fds(
            writers,
            work,
            options.baseline.resolve(),
            options.legacy.resolve(),
            options.repeats,
        )
    else:
        result = _measure_fds(
            {"scale": scale, "formats": formats, "contention": contention}[
                options.scenario
            ],
            work,
            options.repeats,
        )
    print(json.dumps(result, indent=2))
