"""Integrated qualification with inert Nmap output and optional loopback truth."""

import hashlib
import http.client
import json
import os
import resource
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from argos.backend.api.routes.results import database as result_database
from argos.backend.attack.pentest import execution_manager, nmap_extended
from argos.backend.attack.pentest.authorized_execution import AuthorizedNmapRunner
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.nmap_consultation import public_receipt_summary
from argos.backend.attack.recon import application_network, network
from argos.backend.attack.recon.application_mapping import (
    application_report,
    map_application,
)
from argos.backend.attack.web.contracts import WebRequest
from argos.backend.attack.web.runtime import WebRuntime
from argos.backend.attack.web.transport import HTTPExchange
from argos.backend.core.config import ResultSource
from argos.backend.core.isolated_worker import WorkerResult
from argos.backend.core.lifecycle.archive import Request, State, capture, verify
from argos.backend.core.network_worker import NetworkWorker
from argos.backend.core.observability.journal import ArchiveGrant

from test_application_mapping import assert_integrity, node
from test_lifecycle_archive import _spec
from test_recon_network import application, missions
from test_web_runtime import Resolver, Worker

LOOPBACK = "127.0.0.1"
BODY = b'<a href="/visible">visible</a>'


@pytest.mark.parametrize("terminal", ["open", "closed", "timed_out"])
@pytest.mark.parametrize(
    "local_truth",
    [
        False,
        pytest.param(
            True,
            marks=pytest.mark.skipif(
                os.environ.get("ARGOS_TEST_NMAP_LOOPBACK_TRUTH") != "1",
                reason="Uses the existing benign HTTP fixture on loopback",
            ),
        ),
    ],
)
def test_integrated_nmap_capture_and_mapping(
    tmp_path, monkeypatch, terminal, local_truth
):
    readings = {}
    calls = {}

    @contextmanager
    def measure(name):
        start = time.monotonic_ns()
        cpu = time.process_time_ns()
        try:
            yield
        finally:
            elapsed = time.monotonic_ns() - start
            used = time.process_time_ns() - cpu
            row = readings.setdefault(name, {"wall_ns": 0, "cpu_ns": 0, "calls": 0})
            row["wall_ns"] += elapsed
            row["cpu_ns"] += used
            row["calls"] += 1

    def trace(owner, name, label):
        original = getattr(owner, name)

        def measured(*args, **kwargs):
            calls[label] = calls.get(label, 0) + 1
            with measure(label):
                return original(*args, **kwargs)

        monkeypatch.setattr(owner, name, measured)

    service = (
        application()
        if local_truth
        else nullcontext((f"http://{LOOPBACK}:8080/", [], 8080))
    )
    with service as (url, requested, port):
        if local_truth:
            connection = http.client.HTTPConnection(LOOPBACK, port, timeout=2)
            try:
                with measure("loopback_http_truth"):
                    connection.request("GET", "/")
                    response = connection.getresponse()
                    assert response.status == 200 and response.read() == BODY
            finally:
                connection.close()
            assert requested == ["/"]
        source_root = tmp_path / "source"
        source_root.mkdir(mode=0o700)
        db, verifier, web_id, mission_id = missions(source_root, url)
        trace(JobStore, "advance", "job_store_transitions")
        trace(JobStore, "read_verified", "verified_receipt_reads")
        trace(execution_manager, "parse_nmap_capture", "capture_normalization")
        trace(application_network, "read_nmap", "mapping_normalization")
        trace(nmap_extended, "read_nmap", "consultation_normalization")

        def fixture_profile(self, job_id, owner, arguments, policy):
            assert owner == mission_id and policy.target_ip == LOOPBACK
            assert tuple(policy.ports) == (port,)
            return {
                "job_id": str(job_id),
                "mission_id": str(owner),
                "target_ip": policy.target_ip,
                "connect_ip": policy.connect_ip,
                "ports": list(policy.ports),
                "arguments": list(arguments[:-1] + (policy.connect_ip,)),
            }

        effective = "10.253.0.2"
        rows = (
            f'<nmaprun version="7.99" xmloutputversion="1.05"><host>'
            f'<address addr="{effective}" addrtype="ipv4"/><ports>'
            f'<port protocol="tcp" portid="{port}"><state state="'
            f'{"open" if terminal == "timed_out" else terminal}"/></port>'
            f"</ports></host>"
        ).encode()
        complete = terminal != "timed_out"
        xml = rows + (
            b'<runstats><finished exit="success"/></runstats></nmaprun>'
            if complete
            else b""
        )

        def capture_fixture(self, arguments, *, policy, cancel, active):
            assert arguments[-1] == policy.connect_ip == effective
            assert not cancel.is_set() and active()
            return WorkerResult(
                "completed" if complete else "timed_out",
                0 if complete else -15,
                xml,
                b"",
            )

        monkeypatch.setattr(NetworkWorker, "profile", fixture_profile)
        monkeypatch.setattr(NetworkWorker, "run_in_scope", capture_fixture)
        monkeypatch.setattr(
            network,
            "AuthorizedNmapRunner",
            lambda path, approval: AuthorizedNmapRunner(
                path, approval, executable="fixture-only"
            ),
        )
        worker = Worker()
        worker.response = HTTPExchange(
            "completed",
            None,
            200,
            (("Content-Type", "text/html"),),
            BODY,
            True,
        )
        with measure("integrated_total"):
            with measure("http_fixture_and_store"):
                with WebRuntime(
                    db, verifier, worker=worker, resolver=Resolver()
                ) as web:
                    request_id = web.submit(WebRequest(web_id, url))
                    assert web.run(request_id).state == "completed"

            with measure("network_capture_fixture_and_store"):
                run = network.run_network(
                    db, verifier, mission_id, targets=(LOOPBACK,), ports=(port,)
                )
            [stage] = run["stages"]
            assert stage["state"] == ("completed" if complete else "timed_out")
            job_id, run_id = UUID(stage["job_id"]), UUID(run["id"])
            receipt = stage["evidence_sha256"]
            with JobStore(db) as store:
                _, proof = store.read_verified(job_id)
            assert proof is not None
            assert proof.receipt.record_sha256 == receipt
            assert proof.receipt.xml_sha256 == hashlib.sha256(xml).hexdigest()
            assert proof.record.stdout_xml == xml
            assert proof.record.capture is not None
            assert proof.record.capture.supervised_ns is not None

            with measure("application_mapping"):
                mapped = map_application(db, web_id, run_id)
            assert calls.get("mapping_normalization", 0) == int(complete)
            assert_integrity(mapped)
            operation = node(mapped, "http_operation", [url, "GET"])
            assert any(
                o["attribute"] == "response_status" and o["value"] == 200
                for o in operation["observations"]
            )
            sources = {source["source_id"]: source for source in mapped["sources"]}
            http_mission = str(web_id)
            assert any(
                source["kind"] == "http" and source["mission_id"] == http_mission
                for source in sources.values()
            )
            assert any(
                source["kind"] == "nmap"
                and source["sha256"] == receipt
                and source["mission_id"] == str(mission_id)
                for source in sources.values()
            )
            assert sum(
                edge["relation"] == "network_endpoint" for edge in mapped["relations"]
            ) == int(terminal == "open")
            if complete:
                endpoint = node(mapped, "service", f"tcp://{LOOPBACK}:{port}")
                assert [
                    claim["value"]
                    for claim in endpoint["observations"]
                    if claim["attribute"] == "port_state"
                ] == [terminal]

            with measure("mission_consultation"):
                with result_database(ResultSource(label="Local", database=db)) as web:
                    live = nmap_extended.project_mission(
                        web.db,
                        "local",
                        mission_id,
                        job_id,
                        expected_receipt=receipt,
                    )
            with measure("public_restitution"):
                summary = public_receipt_summary(live)
                wire = nmap_extended.projection_bytes(summary)
            assert summary["source"]["receipt_sha256"] == receipt
            assert summary["observations"]["availability"] == (
                "available" if complete else "unavailable"
            )

            with measure("application_report"):
                assert application_report(db, UUID(mapped["id"])) == mapped
            assert calls.get("capture_normalization", 0) == int(complete)
            assert calls.get("mapping_normalization", 0) == 2 * int(complete)
            assert requested == (["/"] if local_truth else [])

        original = db.read_bytes()
        workspace = tmp_path / "workspace"
        workspace.mkdir(mode=0o700)
        with measure("archive_capture_and_restore"):
            spec = Request.parse(_spec([(f"data/{db.name}", "sqlite", "data")]))
            artifact = capture(workspace, {"data": db.parent}, spec, encoding="plain")
            assert (
                verify(workspace, artifact["manifest_id"], restore_into="test")["state"]
                == State.RESTORE_TESTED
            )
        restored = workspace / "isolated-test" / "data"
        grant = ArchiveGrant(restored, Path(db.name), uuid4(), frozenset({mission_id}))
        with measure("restored_archive_consultation"):
            offline = nmap_extended.project_archive(
                grant, mission_id, job_id, expected_receipt=receipt
            )
        assert calls["consultation_normalization"] == 2
        assert {k: v for k, v in live.items() if k != "source"} == {
            k: v for k, v in offline.items() if k != "source"
        }
        assert offline["source"]["receipt_sha256"] == receipt
        assert offline["source"]["xml_sha256"] == proof.receipt.xml_sha256
        with pytest.raises(PermissionError):
            nmap_extended.project_archive(
                grant, web_id, job_id, expected_receipt=receipt
            )
        assert application_report(restored / db.name, UUID(mapped["id"])) == mapped
        assert db.read_bytes() == original == (restored / db.name).read_bytes()

        print(
            json.dumps(
                {
                    "case": terminal,
                    "loopback_truth": local_truth,
                    "timings": readings,
                    "peak_process_rss_kib": resource.getrusage(
                        resource.RUSAGE_SELF
                    ).ru_maxrss,
                    "fixture_supervision_ns": proof.record.capture.supervised_ns,
                    "xml_bytes": len(xml),
                    "public_projection_bytes": len(wire),
                },
                sort_keys=True,
            )
        )
