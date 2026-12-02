"""Measure existing Gobuster receipts and their public projection offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import time
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path
from statistics import median
from uuid import UUID

from argos.backend.api.routes.results import details
from argos.backend.attack.recon.calibration import verify_control
from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.receipts import WebIntegrityError, digest
from argos.backend.attack.web.store import WebStore
from argos.backend.core.config import ResultSource
from argos.backend.core.mission_store import MissionStore

EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()
SIDECARS = ("-wal", "-shm", "-journal")


def read_observations(web, run, stage):
    mission_id = UUID(run["mission_id"])
    record = MissionStore("", connection=web.db).get(mission_id)
    if record is None or record.web_configuration is None:
        raise WebIntegrityError("Missing Web mission configuration")
    config = json.loads(record.web_configuration)
    seed = next(
        (seed for seed in config["seeds"] if digest(seed) == stage["seed_sha256"]),
        None,
    )
    if seed is None:
        raise WebIntegrityError("Missing stage seed binding")
    calibrations = Counter()
    for control in stage.get("calibration", ()):
        verified = verify_control(web, mission_id, seed, control["request_id"])
        if verified == control:
            calibrations["bound"] += 1
        elif verified and control == {
            key: value for key, value in verified.items() if key != "evidence_sha256"
        }:
            calibrations["legacy_missing_digest"] += 1
        else:
            raise WebIntegrityError("Calibration differs")

    statuses = Counter()
    bindings = Counter()
    urls = Counter()
    requests = stage["requests"]
    for item in requests:
        request_id = UUID(item["request_id"])
        request, row = web.private_request(request_id)
        proof = web.evidence(request_id)
        if (
            request.mission_id != mission_id
            or request.method != "GET"
            or row["configuration_sha256"] != run["configuration_sha256"]
            or digest(request.url) != item["url_sha256"]
            or row["state"] != item["state"]
            or row["error"] != item["error"]
            or not proof
            or digest(proof) != item["evidence_sha256"]
            or proof["response"] != item["response"]
        ):
            raise WebIntegrityError("Gobuster HTTP observation differs")
        urls[item["url_sha256"]] += 1
        response = proof["response"]
        statuses[str(response.get("status")) if response else "unavailable"] += 1
        bindings["with_body_binding" if proof.get("tool_response") else "without"] += 1
    return dict(
        verified=len(requests),
        statuses=dict(statuses),
        body_bindings=dict(bindings),
        repeated_url_observations=len(requests) - len(urls),
        calibrations=dict(calibrations),
    )


def measure(path, repetitions):
    path = path.absolute()
    check_input(path)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    source = ResultSource(label="Qualification", database=path)
    samples = {"snapshot": [], "http_receipts": [], "public_details": []}
    with closing(
        sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        archive = ReconStore(path, archive=db)
        web = WebStore(path, archive=db)
        run_ids = db.execute("SELECT id FROM recon_runs LIMIT 2").fetchall()
        if len(run_ids) != 1:
            raise ValueError("Expected one archived Recon run")
        (run_id,) = run_ids[0]
        for _ in range(repetitions):
            start = time.perf_counter_ns()
            run = archive.get(UUID(run_id))
            (stage,) = [item for item in run["stages"] if item["tool"] == "gobuster"]
            snapshot_end = time.perf_counter_ns()
            receipts = read_observations(web, run, stage)
            receipt_end = time.perf_counter_ns()
            projection = details(web, source, UUID(run["mission_id"]))
            projection_end = time.perf_counter_ns()
            samples["snapshot"].append(snapshot_end - start)
            samples["http_receipts"].append(receipt_end - snapshot_end)
            samples["public_details"].append(projection_end - receipt_end)

    check_input(path)
    if sha != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("Archive changed during measurement")
    public_requests = {
        item["id"]: item
        for item in projection["requests"]
        if item["tool"] == "gobuster"
    }
    expected = {item["request_id"] for item in stage["requests"]}
    for item in stage["requests"]:
        public = public_requests.get(item["request_id"])
        if public is None or (
            public["evidence_sha256"] != item["evidence_sha256"]
            or public["state"] != item["state"]
            or public["http_status"] != (item["response"] or {}).get("status")
        ):
            raise WebIntegrityError("Gobuster projection differs")
    if set(public_requests) != expected:
        raise WebIntegrityError("Unexpected Gobuster request in projection")

    return dict(
        archive_sha256=sha,
        archive_bytes=path.stat().st_size,
        binary_sha256=stage["binary_sha256"],
        version=stage["installation"]["version"],
        state=stage["state"],
        reason=stage["reason"],
        errors=stage["errors"],
        exit_code=stage["exit_code"],
        entries=stage["wordlist_entries"],
        with_response=stage["entries_with_response"],
        without_response=stage["entries_without_response"],
        empty_stdout_digest=stage["stdout_sha256"] == EMPTY_SHA256,
        empty_stderr_digest=stage["stderr_sha256"] == EMPTY_SHA256,
        archived_stage_seconds=(
            datetime.fromisoformat(stage["finished_at"])
            - datetime.fromisoformat(stage["started_at"])
        ).total_seconds(),
        receipts=receipts,
        public_classifications=dict(
            Counter(item["classification"] for item in public_requests.values())
        ),
        timings_ms={
            key: dict(
                first=values[0] / 1e6,
                warm_median=median(values[1:]) / 1e6,
                warm_p95=sorted(values[1:])[math.ceil(0.95 * (repetitions - 1)) - 1]
                / 1e6,
            )
            for key, values in samples.items()
        },
    )


def check_input(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular offline archive")
    if any(Path(str(path) + suffix).exists() for suffix in SIDECARS):
        raise ValueError("Archive with SQLite sidecars is unsupported")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+")
    parser.add_argument("--repetitions", type=int, default=31)
    args = parser.parse_args()
    if args.repetitions < 2:
        parser.error("Expected at least two repetitions")
    for index, archive in enumerate(args.archives, start=1):
        try:
            print(json.dumps(dict(input=index, **measure(archive, args.repetitions))))
        except (
            ValueError,
            KeyError,
            TypeError,
            sqlite3.Error,
            WebIntegrityError,
        ) as error:
            parser.exit(1, f"Archive {index}: {type(error).__name__}\n")


if __name__ == "__main__":
    main()
