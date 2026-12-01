"""Compare the standalone readers on pinned and generated synthetic XML.

Run from the checkout with python -m benchmarks.recon_v2.nmap_extended.
Each sample uses a fresh Python process and no target, file import or worker.
"""

import argparse
import hashlib
import json
import math
import platform
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import cast

from argos.backend.attack.pentest.nmap_extended import project_fixture, projection_bytes
from argos.backend.attack.pentest.nmap_xml_input import Strategy

_FIXTURES = Path(__file__).resolve().parents[2] / "tests/fixtures/nmap_qualification"
_CLOSE = b'<runstats><finished exit="success"/></runstats></nmaprun>'


def _case(name: str) -> bytes:
    if name == "pinned":
        return (_FIXTURES / "extended_v1.xml").read_bytes()
    if name == "sparse":
        return b"<nmaprun>" + b"<padding/>" * 49_990 + _CLOSE
    if name == "dense":
        ports = b"".join(
            f'<port protocol="tcp" portid="{port}"><state state="open"/>'
            '<service name="example" product="Synthetic" conf="8"/></port>'.encode()
            for port in range(1, 65)
        )
        return (
            b"<nmaprun>"
            + b"".join(
                f'<host><address addr="192.0.2.{host}"/><ports>'.encode()
                + ports
                + b"</ports></host>"
                for host in range(1, 17)
            )
            + _CLOSE
        )
    return b"<nmaprun>" + b"<padding/>" * 49_990 + b"<host></host>"


def _sample(case: str, strategy: Strategy) -> dict:
    xml = _case(case)
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    start = time.monotonic_ns()
    report = project_fixture(xml, strategy=strategy)
    output = projection_bytes(report)
    elapsed = time.monotonic_ns() - start
    return {
        "input_sha256": hashlib.sha256(xml).hexdigest(),
        "input_bytes": len(xml),
        "projection_sha256": hashlib.sha256(output).hexdigest(),
        "projection_bytes": len(output),
        "document_state": report["capture"]["document_state"],
        "elapsed_ns": elapsed,
        "baseline_rss_kib": before,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


def _compare(repeats: int) -> dict:
    report = {
        "python": platform.python_version(),
        "system": platform.platform(),
        "repeats_per_strategy": repeats,
        "cases": {},
    }
    for case in ("pinned", "dense", "sparse", "interrupted"):
        strategies = ("tree", "incremental")
        samples: dict[str, list[dict]] = {strategy: [] for strategy in strategies}
        for index in range(repeats):
            for strategy in strategies[:: 1 if index % 2 == 0 else -1]:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "benchmarks.recon_v2.nmap_extended",
                        "--sample",
                        case,
                        strategy,
                    ],
                    check=True,
                    capture_output=True,
                    timeout=30,
                )
                samples[strategy].append(json.loads(result.stdout))
        stable = {
            (row["input_sha256"], row["projection_sha256"])
            for rows in samples.values()
            for row in rows
        }
        if len(stable) != 1:
            raise ValueError(f"Projection differs for {case}")
        first = samples["tree"][0]
        case_result = {
            key: first[key]
            for key in (
                "input_sha256",
                "input_bytes",
                "projection_sha256",
                "projection_bytes",
                "document_state",
            )
        }
        for strategy, rows in samples.items():
            elapsed = sorted(row["elapsed_ns"] for row in rows)
            case_result[strategy] = {
                "median_ms": round(statistics.median(elapsed) / 1e6, 3),
                "p95_ms": round(elapsed[math.ceil(0.95 * len(elapsed)) - 1] / 1e6, 3),
                "median_peak_rss_kib": statistics.median(
                    row["peak_rss_kib"] for row in rows
                ),
                "median_baseline_rss_kib": statistics.median(
                    row["baseline_rss_kib"] for row in rows
                ),
            }
        report["cases"][case] = case_result
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=15)
    parser.add_argument("--sample", nargs=2, metavar=("CASE", "STRATEGY"))
    args = parser.parse_args()
    if sys.platform != "linux" or not 1 <= args.repeats <= 100:
        parser.error("Linux and 1 to 100 repeats are required")
    if args.sample is not None:
        case, strategy = args.sample
        if case not in {"pinned", "dense", "sparse", "interrupted"} or strategy not in {
            "tree",
            "incremental",
        }:
            parser.error("Invalid synthetic benchmark sample")
        print(json.dumps(_sample(case, cast(Strategy, strategy))))
        return
    print(json.dumps(_compare(args.repeats), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
