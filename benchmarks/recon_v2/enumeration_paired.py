"""Compare readback of equivalent synthetic records without network or tools."""

import hashlib
import json
import sqlite3
from contextlib import ExitStack, closing
from datetime import UTC, datetime, timedelta
from math import ceil
from pathlib import Path
from shutil import copyfile
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns
from unittest.mock import Mock, patch
from uuid import UUID, uuid4

from argos.backend.api.routes.results import details
from argos.backend.attack.recon.cli import verify_report_observations
from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.config import WebMissionConfig
from argos.backend.attack.web.contracts import ResolvedWebTarget, WebRequest
from argos.backend.attack.web.receipts import digest, request_data
from argos.backend.attack.web.resolver import WebResolver
from argos.backend.attack.web.runtime import WebRuntime
from argos.backend.attack.web.store import WebStore
from argos.backend.attack.web.transport import HTTPExchange, HTTPWorker
from argos.backend.core.approvals import ApprovalVerifier, issue_offline_approval
from argos.backend.core.config import ResultSource
from argos.backend.core.mission_store import MissionStore
from argos.backend.core.missions import Mission
from benchmarks.recon_v2.gobuster_archive import check_input, read_observations
from benchmarks.recon_v2.gobuster_paired import sha256
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

TOOLS = ("gobuster", "ffuf")
SAMPLES = 10
WARMUP = 3


def build_archives(root, count):
    seed = "http://fixture.invalid/"
    config = WebMissionConfig.from_dict(
        {
            "schema_version": 2,
            "name": "Synthetic readback",
            "seeds": [seed],
            "capabilities": ["http.discover"],
            "destination": {"kind": "evaluation_private", "networks": ["127.0.0.1/32"]},
            "limits": {"max_requests": count, "requests_per_second": 100},
        }
    )
    now = datetime.now(UTC)
    mission = Mission.draft(config.name, "synthetic", now + timedelta(hours=1))
    record = config.to_record(mission)
    key = Ed25519PrivateKey.generate()
    verifier = ApprovalVerifier(key.public_key())
    paths = {tool: root / f"{tool}.sqlite" for tool in TOOLS}
    path = paths["gobuster"]
    with MissionStore(path) as store:
        store.create(record)
        store.activate_reviewed(
            mission.id,
            issue_offline_approval(record, "fixture", now + timedelta(minutes=10), key),
            verifier,
        )
    resolver = Mock(spec=WebResolver)
    resolver.resolve.side_effect = lambda *args, **kwargs: ResolvedWebTarget(
        "fixture.invalid", ("127.0.0.1",), datetime.now(UTC)
    )
    worker = Mock(spec=HTTPWorker)
    worker.profile.side_effect = lambda plan: dict(
        version=1,
        request_id=str(plan.preflight.request.request_id),
        request_sha256=digest(request_data(plan.preflight.request)),
        configuration_sha256=plan.preflight.configuration_sha256,
        target_ip=plan.target_ip,
    )
    references, expected = [], {}
    with WebRuntime(path, verifier, resolver=resolver, worker=worker) as runtime:
        for index in range(count):
            url = f"{seed}records/{index:04d}"
            status = 200 if index % 2 == 0 else 404
            body = f"sample {index:04d}".encode()
            worker.exchange.return_value = HTTPExchange(
                "completed", None, status, (), body, True
            )
            rid = runtime.submit(WebRequest(mission.id, url))
            snapshot = runtime.run(rid, _responses=[])
            proof = runtime.evidence(rid)
            assert proof is not None and proof["response"], (count, index, snapshot)
            assert proof["response"]["status"] == status
            references.append(
                dict(
                    request_id=str(rid),
                    url_sha256=digest(url),
                    evidence_sha256=snapshot.evidence_sha256,
                    state="completed",
                    error=None,
                    response=proof["response"],
                    enumeration_role="entry",
                    delivery="unknown",
                )
            )
            expected[url] = (status, body)
    assert worker.exchange.call_count == count
    report = dict(
        id=str(uuid4()),
        mission_id=str(mission.id),
        created_at=now.isoformat(),
        configuration_sha256=proof["configuration_sha256"],
        runtime_owner_id=str(runtime.owner),
        status="completed",
    )
    stage = dict(state="completed", observation_version=1, requests=references)
    check_input(path)
    copyfile(path, paths["ffuf"])
    for tool, target in paths.items():
        with ReconStore(target) as store:
            store.initialize()
            store.save(dict(report, stages=[dict(stage, tool=tool)]))
    return paths, expected


def sample(operation):
    wall, cpu = perf_counter_ns(), process_time_ns()
    operation()
    return (perf_counter_ns() - wall) / 1e6, (process_time_ns() - cpu) / 1e6


def stats(values):
    return dict(
        p50=median(values),
        p95=sorted(values)[ceil(0.95 * len(values)) - 1],
        spread=max(values) - min(values),
    )


def measure(paths, expected):
    for path in paths.values():
        check_input(path)
    hashes = {tool: sha256(path) for tool, path in paths.items()}
    operations, contracts = {}, {}
    with ExitStack() as stack:
        for tool, path in paths.items():
            conn = stack.enter_context(
                closing(
                    sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
                )
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA query_only=ON")
            assert [tuple(row) for row in conn.execute("PRAGMA quick_check")] == [
                ("ok",)
            ]
            assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
            web = WebStore(path, archive=conn)
            ((run_id,),) = conn.execute("SELECT id FROM recon_runs").fetchall()
            report = ReconStore(path, archive=conn).get(UUID(run_id))
            (stage,) = report["stages"]
            source = ResultSource(label="Synthetic", database=path)
            mission_id = UUID(report["mission_id"])
            verify_report_observations(web, report)
            readings = read_observations(web, report, stage)
            projection = details(web, source, mission_id)
            assert readings["verified"] == len(expected)
            assert readings["body_bindings"] == {"with_body_binding": len(expected)}
            assert readings["calibrations"] == {}
            rows = projection["requests"]
            assert len(rows) == len(expected)
            assert {row["url"] for row in rows} == expected.keys()
            for row in rows:
                status, body = expected[row["url"]]
                assert row["http_status"] == status
                assert row["classification"] == (
                    "unverified" if status == 200 else "http_error"
                )
                assert row["stage"] == {"run_id": run_id, "index": 0}
                assert row["enumeration_role"] == "entry"
                assert row["delivery"] == "unknown"
                assert row["response_availability"] == "response_available"
                assert row["verification"] == "verified"
                request, saved, proof, _ = web.verified_observation(UUID(row["id"]))
                assert request.url == row["url"]
                assert row["evidence_sha256"] == saved["evidence_sha256"]
                assert proof is not None
                binding = proof["tool_response"]
                assert binding["status"] == status
                assert binding["body_bytes"] == len(body)
                assert binding["body_sha256"] == hashlib.sha256(body).hexdigest()
            for item in rows + projection["tools"]:
                assert item.pop("tool") == tool
            contracts[tool] = (readings, projection)
            operations[tool] = {
                "receipts": lambda w=web, r=report, s=stage: read_observations(w, r, s),
                "projection": lambda w=web, s=source, m=mission_id: details(w, s, m),
            }
        assert contracts["gobuster"] == contracts["ffuf"]
        series = {tool: {phase: [] for phase in operations[tool]} for tool in TOOLS}
        for block in range(-WARMUP, SAMPLES):
            for tool in TOOLS if block % 2 == 0 else TOOLS[::-1]:
                for phase, operation in operations[tool].items():
                    timing = sample(operation)
                    if block >= 0:
                        series[tool][phase].append(timing)
    for tool, path in paths.items():
        check_input(path)
        assert sha256(path) == hashes[tool]
    return {
        tool: {
            phase: {
                metric: stats(values)
                for metric, values in zip(
                    ("wall_ms", "cpu_ms"), zip(*samples, strict=True), strict=True
                )
            }
            for phase, samples in phases.items()
        }
        for tool, phases in series.items()
    }


def main():
    for count in (16, 128):
        with (
            TemporaryDirectory(prefix="argos-readback-") as name,
            patch("socket.socket", side_effect=AssertionError("Unexpected socket")),
            patch("subprocess.Popen", side_effect=AssertionError("Unexpected process")),
        ):
            paths, expected = build_archives(Path(name), count)
            result = measure(paths, expected)
            print(
                json.dumps(
                    dict(
                        receipts_per_tool=count,
                        warmup=WARMUP,
                        samples=SAMPLES,
                        **result,
                    )
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
