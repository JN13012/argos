"""Paired offline Nmap benchmarks against a checkout of the pinned baseline."""

import argparse
import gc
import hashlib
import inspect
import json
import math
import multiprocessing
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from functools import partial
from pathlib import Path
from typing import Any

_CASES = ("fixture", "32_ports", "element_limit", "cut_after_host")
_VIEWS = ("legacy", "extended", "verify", "full", "summary")
_CONCURRENT = ("concurrent_verify", "concurrent_full", "concurrent_summary")
_MODES = ("cold", "warm")
_TARGET = "192.0.2.15"
_BASE = "60dcd27daa2fc12ab3d5c07b87e31b0a75bd62ba"
_EQUIVALENT = "e00dc124508b89d16559d6f8165e78c06ea1c48e"
_PREVIOUS = "aeb6e82bf02a8400e32562d9b29df869423b46fd"
_ROOT = Path(__file__).resolve().parents[2]


def _signature(output: bytes) -> dict:
    stable = output
    if output.startswith(b"{"):
        record = json.loads(output)
        record.pop("reader_version", None)
        stable = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    return {"output_bytes": len(output), "sha256": hashlib.sha256(stable).hexdigest()}


def _sample(read: Callable[[], bytes], warm: bool) -> dict:
    if warm:
        for _ in range(5):
            read()
    baseline_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    cpu = time.process_time_ns()
    wall = time.monotonic_ns()
    output = read()
    elapsed = time.monotonic_ns() - wall
    cpu_elapsed = time.process_time_ns() - cpu
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "wall_ns": elapsed,
        "cpu_ns": cpu_elapsed,
        "peak_rss_kib": peak_rss,
        "start_rss_kib": baseline_rss,
        **_signature(output),
    }


def _concurrent_sample(read: Callable[[], bytes], warm: bool) -> dict:
    if warm:
        for _ in range(5):
            read()
    ready = threading.Barrier(5, timeout=5)

    def consult():
        ready.wait()
        started = time.monotonic_ns()
        cpu = time.thread_time_ns()
        output = read()
        return time.monotonic_ns() - started, time.thread_time_ns() - cpu, output

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(consult) for _ in range(4)]
        gc.collect()
        start_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        started = time.monotonic_ns()
        cpu = time.process_time_ns()
        ready.wait()
        readings = [future.result() for future in futures]
        batch_wall = time.monotonic_ns() - started
        batch_cpu = time.process_time_ns() - cpu
        peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    output = readings[0][2]
    assert all(value == output for _, _, value in readings)
    return {
        "requests": [{"wall_ns": wall, "cpu_ns": cpu} for wall, cpu, _ in readings],
        "batch_wall_ns": batch_wall,
        "batch_cpu_ns": batch_cpu,
        "peak_rss_kib": peak_rss,
        "start_rss_kib": start_rss,
        **_signature(output),
    }


def _child(read, warm, concurrent, connection) -> None:
    with connection:
        # A fork inherits the worker's allocation counters. Start each sample
        # from the same collector state, with automatic collections enabled.
        gc.collect()
        connection.send((_concurrent_sample if concurrent else _sample)(read, warm))


def _worker(checkout: Path | None, *, canonical: bool, populated_archive: bool) -> None:
    # Each worker loads one implementation, with the same benchmark harness.
    if checkout is not None:
        sys.path.insert(0, str(checkout))
    from argos.backend.attack.pentest.models import ScanObservation
    from argos.backend.attack.pentest.nmap_consultation import public_archive_summary
    from argos.backend.attack.pentest.nmap_extended import (
        ReadPlan,
        project_archive,
        project_fixture,
        projection_bytes,
    )

    if canonical:
        from argos.backend.attack.pentest.nmap_projection import (
            NmapParseError,
            project_legacy,
        )
        from argos.backend.attack.pentest.nmap_reader import read_nmap
    else:
        # The historical parser is only available from the pinned witness.
        from argos.backend.attack.pentest.nmap_parser import (
            NmapParseError,
            parse_nmap_capture,
        )

    # Keep the harness from this revision even for a full baseline checkout.
    if checkout is not None:
        del sys.path[0]

    from .nmap_archive import (
        archive_inputs,
        nse_workload,
        prepare_archive,
        verify_receipt,
    )

    supports_summary = "summary" in inspect.signature(project_archive).parameters

    def read(view, xml, ports, plan, grant, mission, job, receipt) -> bytes:
        if view == "verify":
            return verify_receipt(grant, mission, job, receipt)
        if view == "legacy":
            try:
                if canonical:
                    data = project_legacy(read_nmap(xml, plan))
                else:
                    data = parse_nmap_capture(xml, _TARGET, ports)
                record = {
                    "observation": asdict(data[0]),
                    "versions": list(data[1:]),
                }
            except NmapParseError as error:
                record = {"error": str(error)}
            return projection_bytes(record)

        if view == "extended":
            projection = project_fixture(xml, plan=plan)
        elif view == "summary" and supports_summary:
            projection = project_archive(
                grant, mission, job, expected_receipt=receipt, summary=True
            )
        else:
            projection = project_archive(grant, mission, job, expected_receipt=receipt)
            if view == "summary":
                projection = public_archive_summary(projection)
        return projection_bytes(projection)

    inputs = archive_inputs()
    inputs["nse_heavy"] = nse_workload()
    raw = _ROOT / "tests/fixtures/nmap_qualification/contracts/cut-after-host.xml"
    inputs["cut_after_host"] = (
        raw.read_bytes().replace(b"192.0.2.1", _TARGET.encode()),
        (80,),
    )

    def observation(case: str, xml: bytes, ports: tuple[int, ...]):
        if case == "cut_after_host":
            return None
        if populated_archive:
            if canonical:
                plan = ReadPlan(_TARGET, _TARGET, ports)
                return project_legacy(read_nmap(xml, plan))[0]
            return parse_nmap_capture(xml, _TARGET, ports)[0]
        return ScanObservation(_TARGET, ())

    context = multiprocessing.get_context("fork")
    with tempfile.TemporaryDirectory(prefix="argos-nmap-pair-") as scratch:
        path = Path(scratch)
        archived = {
            key: prepare_archive(
                path,
                key,
                xml,
                ports,
                observation(key, xml, ports),
            )
            for key, (xml, ports) in inputs.items()
        }
        original = {key: archive[0].read_bytes() for key, archive in archived.items()}
        for line in sys.stdin:
            case, view, mode = json.loads(line)
            xml, ports = inputs[case]
            plan = ReadPlan(_TARGET, _TARGET, ports)
            _, grant, mission, job, receipt = archived[case]

            concurrent = view in _CONCURRENT
            load = partial(
                read,
                view.removeprefix("concurrent_"),
                xml,
                ports,
                plan,
                grant,
                mission,
                job,
                receipt,
            )
            parent, child = context.Pipe(duplex=False)
            with parent, child:
                process = context.Process(
                    target=_child, args=(load, mode == "warm", concurrent, child)
                )
                process.start()
                child.close()
                if not parent.poll(30):
                    process.kill()
                    process.join()
                    raise TimeoutError("Benchmark sample exceeded 30 seconds")
                row = parent.recv()
                process.join()
                if process.exitcode:
                    raise RuntimeError(
                        f"Benchmark sample failed with {process.exitcode}"
                    )
            row.update(
                input_bytes=len(xml),
                input_sha256=hashlib.sha256(xml).hexdigest(),
                receipt=receipt,
            )
            print(json.dumps(row), flush=True)
        assert set(path.iterdir()) == {archive[0] for archive in archived.values()}
        for key, archive in archived.items():
            assert archive[0].read_bytes() == original[key]


def _stats(samples: list[dict]) -> dict:
    def stats(values):
        return {
            "median": round(statistics.median(values), 3),
            "p95": sorted(values)[math.ceil(0.95 * len(values)) - 1],
        }

    result = {
        metric: stats([row[metric] for row in samples])
        for metric in ("peak_rss_kib", "start_rss_kib")
    }
    if "requests" in samples[0]:
        for metric in ("wall_ns", "cpu_ns"):
            result[metric] = stats(
                [request[metric] for row in samples for request in row["requests"]]
            )
            batch = f"batch_{metric}"
            result[batch] = stats([row[batch] for row in samples])
    else:
        for metric in ("wall_ns", "cpu_ns"):
            result[metric] = stats([row[metric] for row in samples])
    return result


def _gates(view: str, baseline: dict, candidate: dict) -> list[str]:
    view = view.removeprefix("concurrent_")
    if view == "verify":
        return []  # Archive verification alone is the performance control.
    allowances = {
        "wall_ns": 250_000 if view in {"full", "summary"} else 100_000,
        "cpu_ns": 100_000,
        "peak_rss_kib": 1024,
    }
    return [
        f"{metric}.{quantile}"
        for metric, allowance in allowances.items()
        for quantile in ("median", "p95")
        if candidate[metric][quantile] > 1.15 * baseline[metric][quantile] + allowance
    ]


def _verify_baseline(checkout: Path, revision: str) -> None:
    entries = subprocess.check_output(
        ["git", "ls-tree", "-rz", revision, "--", "argos"], cwd=_ROOT
    )
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        description, name = entry.split(b"\t", 1)
        mode, _, expected = description.split()
        path = checkout / name.decode()
        if mode == b"120000":
            content = str(path.readlink()).encode()
        elif path.is_file() and not path.is_symlink():
            content = path.read_bytes()
        else:
            raise ValueError(f"Missing baseline file: {name.decode()}")
        header = f"blob {len(content)}\0".encode()
        digest = hashlib.sha1(header + content, usedforsecurity=False).hexdigest()
        if digest.encode() != expected:
            raise ValueError(f"Baseline file differs: {name.decode()}")


def _comparison(
    baseline: Path,
    repeats: int,
    labels: tuple[str, ...],
    views: tuple[str, ...],
    modes: tuple[str, ...],
    equivalent: Path | None,
    previous: Path | None,
    populated_archive: bool,
) -> dict:
    invocation = [
        sys.executable,
        "-B",
        "-m",
        "benchmarks.recon_v2.nmap_extended",
        "--worker",
    ]
    sources = {"baseline": [str(baseline)]}
    if equivalent is not None:
        sources["equivalent"] = [str(equivalent), "--canonical"]
    if previous is not None:
        sources["previous"] = [str(previous), "--canonical"]
    sources["candidate"] = ["--canonical"]
    archive_option = ["--populated-archive"] if populated_archive else []
    workers = {
        name: subprocess.Popen(
            invocation + options + archive_option,
            cwd=_ROOT,
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        for name, options in sources.items()
    }
    result: dict[str, Any] = {
        "python": platform.python_version(),
        "system": platform.platform(),
        "baseline": _BASE,
        "equivalent": _EQUIVALENT if equivalent is not None else None,
        "previous": _PREVIOUS if previous is not None else None,
        "populated_archive": populated_archive,
        "repeats": repeats,
        "cases": {},
    }
    try:
        for case in labels:
            for view in views:
                for mode in modes:
                    samples: dict[str, list[dict]] = {name: [] for name in workers}
                    ordered = tuple(workers)
                    for index in range(repeats):
                        for name in ordered[:: 1 if index % 2 == 0 else -1]:
                            worker = workers[name]
                            assert (
                                worker.stdin is not None and worker.stdout is not None
                            )
                            worker.stdin.write(json.dumps([case, view, mode]) + "\n")
                            worker.stdin.flush()
                            reply = worker.stdout.readline()
                            if not reply:
                                raise RuntimeError(f"No sample returned by {name}")
                            samples[name].append(json.loads(reply))
                    signatures = {
                        (row["input_sha256"], row["receipt"], row["sha256"])
                        for rows in samples.values()
                        for row in rows
                    }
                    comparable = len(signatures) == 1
                    if (
                        case == "nse_heavy"
                        and view.removeprefix("concurrent_") != "summary"
                    ):
                        # Annex coverage changed after the pinned comparators.
                        assert len({signature[:2] for signature in signatures}) == 1
                        assert all(
                            len({row["sha256"] for row in rows}) == 1
                            for rows in samples.values()
                        )
                    elif not comparable:
                        raise ValueError(
                            f"Output or source differs: {case}/{view}/{mode}"
                        )
                    stats = {key: _stats(rows) for key, rows in samples.items()}
                    gates = _gates(view, stats["baseline"], stats["candidate"])
                    equivalent_gates = (
                        _gates(view, stats["equivalent"], stats["candidate"])
                        if equivalent is not None
                        else None
                    )
                    absolute_gates = []
                    ceiling = {"32_ports": 4_000_000, "element_limit": 175_000_000}.get(
                        case
                    )
                    if ceiling and view in {"full", "summary"} and mode == "warm":
                        if stats["candidate"]["wall_ns"]["p95"] > ceiling:
                            absolute_gates.append("absolute.wall_ns.p95")
                    if case == "element_limit" and view == "legacy":
                        absolute_gates.extend(
                            f"absolute.{metric}.p95"
                            for metric in ("wall_ns", "cpu_ns")
                            if stats["candidate"][metric]["p95"] > 100_000_000
                        )
                    sizes = {
                        key: rows[0]["output_bytes"] for key, rows in samples.items()
                    }
                    if (
                        view.removeprefix("concurrent_") != "verify"
                        and sizes["candidate"] > 1024 * 1024
                    ):
                        absolute_gates.append("output_bytes")
                    result["cases"][f"{case}/{view}/{mode}"] = {
                        **stats,
                        "comparable_outputs": comparable,
                        "failed_gates": gates + absolute_gates if comparable else None,
                        "failed_equivalent_gates": (
                            equivalent_gates + absolute_gates
                            if comparable and equivalent_gates is not None
                            else None
                        ),
                        "failed_absolute_gates": absolute_gates,
                        "output_bytes": sizes,
                        "samples": samples,
                    }
    finally:
        failed = []
        for name, worker in workers.items():
            if worker.stdin is not None:
                worker.stdin.close()
            if worker.wait(timeout=30):
                failed.append(name)
        if failed and sys.exc_info()[0] is None:
            raise RuntimeError(f"Benchmark worker failed: {', '.join(failed)}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help=f"Source snapshot at {_BASE}")
    parser.add_argument(
        "--equivalent", type=Path, help=f"Source snapshot at {_EQUIVALENT}"
    )
    parser.add_argument("--previous", type=Path, help=f"Source snapshot at {_PREVIOUS}")
    parser.add_argument("--populated-archive", action="store_true")
    parser.add_argument("--canonical", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--repeats", type=int, default=60)
    parser.add_argument("--case", choices=(*_CASES, "nse_heavy"), action="append")
    parser.add_argument("--view", choices=(*_VIEWS, *_CONCURRENT), action="append")
    parser.add_argument("--mode", choices=_MODES, action="append")
    parser.add_argument("--worker", type=Path, nargs="?", const=Path())
    args = parser.parse_args()
    if sys.platform != "linux" or not 1 <= args.repeats <= 100:
        parser.error("Linux and 1 to 100 pairs are required")
    if args.worker is not None:
        _worker(
            None if args.worker == Path() else args.worker,
            canonical=args.canonical,
            populated_archive=args.populated_archive,
        )
        return
    if args.baseline is None or not (args.baseline / "argos").is_dir():
        parser.error("Provide the pinned baseline source snapshot with --baseline")
    baseline = args.baseline.resolve()
    _verify_baseline(baseline, _BASE)
    equivalent = args.equivalent.resolve() if args.equivalent is not None else None
    if equivalent is not None:
        _verify_baseline(equivalent, _EQUIVALENT)
    previous = args.previous.resolve() if args.previous is not None else None
    if previous is not None:
        _verify_baseline(previous, _PREVIOUS)
    result = _comparison(
        baseline,
        args.repeats,
        tuple(args.case or _CASES),
        tuple(args.view or _VIEWS),
        tuple(args.mode or _MODES),
        equivalent,
        previous,
        args.populated_archive,
    )
    print(json.dumps(result, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
