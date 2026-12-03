"""Compare two source trees on the same offline Gobuster archive contracts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import resource
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path
from statistics import median
from uuid import UUID

PUBLIC_FIELDS = (
    "id",
    "url",
    "method",
    "tool",
    "state",
    "error",
    "http_status",
    "evidence_sha256",
    "verification",
)


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def worker(root, path, warm):
    sys.path.insert(0, str(root))
    from argos.backend.api.routes.results import details
    from argos.backend.attack.recon.store import ReconStore
    from argos.backend.attack.web.receipts import digest
    from argos.backend.attack.web.store import WebStore
    from argos.backend.core.config import ResultSource
    from benchmarks.recon_v2.gobuster_archive import check_input, read_observations

    check_input(path)
    archive_sha = sha256(path)
    source = ResultSource(label="Qualification", database=path)
    samples = []
    contracts = set()
    with closing(
        sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        archive = ReconStore(path, archive=db)
        web = WebStore(path, archive=db)
        [(run_id,)] = db.execute("SELECT id FROM recon_runs LIMIT 2").fetchall()
        run = archive.get(UUID(run_id))
        (stage,) = [item for item in run["stages"] if item["tool"] == "gobuster"]
        for _ in range(warm + 1):
            wall_start = time.perf_counter_ns()
            cpu_start = time.process_time_ns()
            receipts = read_observations(web, run, stage)
            receipt_cpu = time.process_time_ns() - cpu_start
            receipt_wall = time.perf_counter_ns() - wall_start
            view = details(web, source, UUID(run["mission_id"]))
            checked_api_cpu = time.process_time_ns() - cpu_start
            checked_api_wall = time.perf_counter_ns() - wall_start

            observations = {
                item["id"]: item
                for item in view["requests"]
                if item["tool"] == "gobuster"
            }
            expected = {item["request_id"] for item in stage["requests"]}
            if set(observations) != expected or len(expected) != receipts["verified"]:
                raise ValueError("Archived and public request identities differ")
            for item in stage["requests"]:
                public = observations[item["request_id"]]
                if (
                    public["evidence_sha256"] != item["evidence_sha256"]
                    or public["state"] != item["state"]
                    or public["error"] != item["error"]
                    or public["http_status"] != (item["response"] or {}).get("status")
                ):
                    raise ValueError("Archived and public request fields differ")

            contracts.add(
                digest(
                    {
                        "snapshot": run,
                        "receipts": receipts,
                        "requests": sorted(
                            tuple(item[key] for key in PUBLIC_FIELDS)
                            for item in view["requests"]
                        ),
                        "routes": view["routes"],
                    }
                )
            )
            samples.append(
                {
                    "receipts_wall_ms": receipt_wall / 1e6,
                    "receipts_cpu_ms": receipt_cpu / 1e6,
                    "checked_api_wall_ms": checked_api_wall / 1e6,
                    "checked_api_cpu_ms": checked_api_cpu / 1e6,
                    "api_only_wall_ms": (checked_api_wall - receipt_wall) / 1e6,
                }
            )

    check_input(path)
    if sha256(path) != archive_sha:
        raise ValueError("Archive changed during the comparison")
    (contract,) = contracts
    return dict(
        archive_sha256=archive_sha,
        contract_sha256=contract,
        verified=receipts["verified"],
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        first=samples[0],
        warm=samples[1:],
    )


def compare(roots, path, blocks, warm):
    records = {label: [] for label in roots}
    contract = None
    for block in range(blocks):
        order = tuple(roots) if block % 2 == 0 else tuple(reversed(roots))
        for label in order:
            result = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(Path(__file__).resolve()),
                    "--worker",
                    str(roots[label]),
                    str(path),
                    "--warm",
                    str(warm),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            sample = json.loads(result.stdout)
            signature = sample["archive_sha256"], sample["contract_sha256"]
            if contract is None:
                contract = signature
            elif signature != contract:
                raise ValueError("Paired contracts differ")
            records[label].append(sample)

    return dict(
        archive_sha256=sample["archive_sha256"],
        archive_bytes=path.stat().st_size,
        contract_sha256=sample["contract_sha256"],
        verified=sample["verified"],
        warm_observations=blocks * warm,
        baseline=records["baseline"],
        candidate=records["candidate"],
        summary=summarize(records),
    )


def summarize(records):
    def stats(values):
        return dict(
            p50=median(values),
            p95=sorted(values)[math.ceil(len(values) * 0.95) - 1],
        )

    summary = {}
    for key in records["baseline"][0]["first"]:
        series = {
            label: [sample[key] for record in blocks for sample in record["warm"]]
            for label, blocks in records.items()
        }
        summary[key] = {
            "first": {
                label: stats([record["first"][key] for record in blocks])
                for label, blocks in records.items()
            },
            "warm": {label: stats(values) for label, values in series.items()},
            "paired_block_median_delta": median(
                median(sample[key] for sample in candidate["warm"])
                - median(sample[key] for sample in baseline["warm"])
                for baseline, candidate in zip(
                    records["baseline"], records["candidate"], strict=True
                )
            ),
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--blocks", type=int, default=10)
    parser.add_argument("--warm", type=int, default=3)
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("archives", type=Path, nargs="+")
    args = parser.parse_args()
    paths = [path.absolute() for path in args.archives]
    if min(args.warm, args.blocks) < 1:
        parser.error("Expected positive repetitions")
    if args.worker is not None:
        if len(paths) != 1:
            parser.error("Expected one worker archive")
        print(json.dumps(worker(args.worker.absolute(), paths[0], args.warm)))
        return
    if args.baseline is None or args.candidate is None:
        parser.error("Both source trees are required")
    roots = dict(baseline=args.baseline.absolute(), candidate=args.candidate.absolute())
    for index, archive in enumerate(paths, 1):
        try:
            print(
                json.dumps(
                    dict(input=index, **compare(roots, archive, args.blocks, args.warm))
                ),
                flush=True,
            )
        except subprocess.CalledProcessError:
            parser.exit(1, f"Paired worker failed for archive {index}\n")


if __name__ == "__main__":
    main()
