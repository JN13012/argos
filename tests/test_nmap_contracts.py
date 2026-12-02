"""Offline baseline and independent acceptance vectors for the reader migration."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from subprocess import CompletedProcess

import pytest
from argos.backend.attack.pentest import nmap_extended, nmap_model
from argos.backend.attack.pentest.execution_manager import ExecutionManager, JobState
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.models import ScanObservation
from argos.backend.attack.pentest.nmap_consultation import public_receipt_summary
from argos.backend.attack.pentest.nmap_contract import NmapParseError
from argos.backend.attack.pentest.nmap_extended import (
    ReadPlan,
    _read_projection,
    project_archive,
    project_fixture,
    projection_bytes,
)
from argos.backend.attack.pentest.nmap_model import Document
from argos.backend.attack.pentest.nmap_projection import project_legacy
from argos.backend.attack.pentest.nmap_reader import read_nmap
from argos.backend.attack.pentest.nmap_runner import NmapRunner
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.isolated_worker import WorkerResult
from argos.backend.core.network_policy import NetworkPolicy
from argos.backend.core.scope import TargetScope
from benchmarks.recon_v2.nmap_archive import nse_workload, prepare_archive
from benchmarks.recon_v2.nmap_extended import _verify_baseline

from test_execution_manager import approved, synthetic_nmap_worker, wait_state
from test_nmap_runner import active_lab

CONTRACTS = Path(__file__).parent / "fixtures" / "nmap_qualification" / "contracts"
DIVERGENCES = json.loads((CONTRACTS / "divergences.json").read_text())
CONSUMERS = json.loads((CONTRACTS / "consumers.json").read_text())
TARGET = DIVERGENCES["target"]
PLAN = ReadPlan(TARGET, TARGET, tuple(DIVERGENCES["tcp_ports"]))
PREVIOUS_READER = "4b2c4dfd176b569e62483a835052657d14edb7a4"


@pytest.fixture(scope="module")
def previous_reader_checkout():
    if not (path := os.environ.get("ARGOS_TEST_NMAP_PREVIOUS_CHECKOUT")):
        return None
    checkout = Path(path).resolve()
    _verify_baseline(checkout, PREVIOUS_READER)
    return checkout


def pinned_xml(case):
    content = (CONTRACTS / case["file"]).read_bytes()
    assert hashlib.sha256(content).hexdigest() == case["sha256"]
    return content


_REOPEN_PREVIOUS = """
import json
import sys
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

checkout, database, job = sys.argv[1:]
sys.path.insert(0, checkout)
import argos
from argos.backend.attack.pentest.authorized_execution import AuthorizedNmapRunner
from argos.backend.attack.pentest.execution_manager import ExecutionManager
from argos.backend.core.approvals import ApprovalVerifier
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

assert Path(argos.__file__).resolve().is_relative_to(checkout), argos.__file__
expected = json.load(sys.stdin)
runner = AuthorizedNmapRunner(
    database, ApprovalVerifier(Ed25519PrivateKey.generate().public_key()),
    executable="fixture-only",
)
module = "argos.backend.attack.pentest.execution_manager"
with (
    patch("subprocess.Popen", side_effect=AssertionError("unexpected dispatch")),
    patch(
        f"{module}.parse_nmap_capture",
        side_effect=AssertionError("unexpected parse"),
    ),
    ExecutionManager(runner, local_processes=True) as manager,
):
    job_id = UUID(job)
    snapshot = manager.get(job_id)
    proof = manager.verified_evidence(job_id)
    result = manager.result(job_id)
    assert snapshot.state.value == expected["state"]
    assert snapshot.error == expected["error"]
    assert str(snapshot.mission_id) == expected["mission_id"]
    assert proof.receipt.record_sha256 == expected["receipt_sha256"]
    assert proof.receipt.xml_sha256 == expected["xml_sha256"]
    assert proof.receipt.stderr_sha256 == expected["stderr_sha256"]
    assert proof.capture_sha256 == expected["capture_sha256"]
    assert proof.record.capture.parser_revision == expected["revision"]
    if proof.record.observation is None:
        assert result is None
    else:
        assert result.observation == proof.record.observation
"""


@pytest.mark.parametrize("isolated", [False, True], ids=["local", "isolated"])
@pytest.mark.parametrize("name", DIVERGENCES["cases"])
def test_canonical_verdict_persists_and_previous_reader_reopens(
    tmp_path, monkeypatch, previous_reader_checkout, name, isolated
):
    case = DIVERGENCES["cases"][name]
    target = "127.0.0.1"
    effective = NetworkPolicy(target, PLAN.tcp_ports).connect_ip if isolated else target
    xml = pinned_xml(case).replace(TARGET.encode(), effective.encode())
    raw_stderr = b"synthetic diagnostic"
    canonical = case["canonical"]
    complete = canonical["document_state"] == "complete"
    terminal = JobState.COMPLETED if complete else JobState.FAILED
    runner, mission = approved(tmp_path)
    plan = ScanPlan("offline-migration", PLAN.tcp_ports, False, "Synthetic")

    class Process:
        returncode = 0

        def __init__(self, _args, *, stdout, stderr, **_kwargs):
            stdout.write(xml)
            stderr.write(raw_stderr)

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

    with monkeypatch.context() as process:
        process.setattr(
            "argos.backend.attack.pentest.execution_manager.subprocess.Popen", Process
        )
        worker = None
        if isolated:
            worker, _ = synthetic_nmap_worker(
                process, WorkerResult("completed", 0, xml, raw_stderr)
            )
        with ExecutionManager(
            runner, local_processes=not isolated, network_worker=worker
        ) as manager:
            job = manager.submit(mission, target, plan)
            snapshot = wait_state(manager, job, terminal)
            proof = manager.verified_evidence(job)
    assert proof is not None and proof.record.capture is not None
    assert proof.record.stdout_xml == xml
    assert proof.record.stderr == raw_stderr
    assert proof.record.arguments[-1] == effective
    assert proof.record.capture.parser_revision == nmap_model.READER_VERSION
    observation = proof.record.observation
    if complete:
        assert observation is not None and observation.target == target
        assert [[p.port, p.state] for p in observation.ports] == [
            row[:2] for row in canonical["rows"]
        ]
    else:
        assert observation is None and snapshot.error
    if previous_reader_checkout is None:
        return
    completed = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            _REOPEN_PREVIOUS,
            str(previous_reader_checkout),
            str(runner.database_path),
            str(job),
        ],
        input=json.dumps(
            {
                "state": terminal.value,
                "error": snapshot.error,
                "mission_id": str(mission),
                "receipt_sha256": proof.receipt.record_sha256,
                "xml_sha256": proof.receipt.xml_sha256,
                "stderr_sha256": proof.receipt.stderr_sha256,
                "capture_sha256": proof.capture_sha256,
                "revision": nmap_model.READER_VERSION,
            }
        ),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    with JobStore(runner.database_path) as store:
        restored, reopened = store.read_verified(job)
    assert restored is not None and restored.snapshot == snapshot
    assert reopened == proof


@pytest.mark.parametrize("name", DIVERGENCES["cases"])
def test_canonical_contract(name):
    case = DIVERGENCES["cases"][name]
    xml = pinned_xml(case)
    observed = project_fixture(xml, plan=PLAN)
    hosts = observed["observations"].get("value", [])
    rows = []
    unresolved = None
    if hosts:
        [host] = hosts
        assert host["addresses"][0]["value"] == TARGET
        ports = host["ports"]
        unresolved = ports["unresolved"]["value"]
        rows = [
            [
                item["port"]["number"],
                item["state"]["value"],
                item["state"]["provenance"]["kind"],
            ]
            for item in ports["explicit"] + ports["attributed"]
        ]
    assert observed["observations"]["availability"] == (
        "available"
        if case["canonical"]["document_state"] == "complete"
        else "unavailable"
    )
    assert {
        "document_state": observed["capture"]["document_state"],
        "rows": rows,
        "unresolved": unresolved,
        "diagnostics": [d["code"] for d in observed["diagnostics"]],
    } == case["canonical"]

    canonical = read_nmap(xml, PLAN)
    assert isinstance(canonical, Document)
    assert canonical.schema_version == 1
    assert observed["reader_version"] == 3
    assert canonical.state == case["canonical"]["document_state"]
    assert [item.code for item in canonical.diagnostics] == case["canonical"][
        "diagnostics"
    ]
    if canonical.state != "complete":
        assert canonical.hosts == ()
        with pytest.raises(NmapParseError):
            project_legacy(canonical)
        return
    projected, _, _ = project_legacy(canonical)
    assert [[row.port, row.state] for row in projected.ports] == [
        row[:2] for row in case["canonical"]["rows"]
    ]
    if name == "implicit-addrtype":
        assert canonical.hosts[0].addresses[0].defaulted is True
        assert hosts[0]["addresses"][0]["family_origin"] == "dtd_default"
    if name == "aggregate-subset":
        [group] = canonical.hosts[0].ports.aggregates
        assert group.reasons[0].ports == "80"
    if name == "aggregate-leading-zero":
        [group] = canonical.hosts[0].ports.aggregates
        assert group.count == 1
        assert observed["source"]["xml_sha256"] == case["sha256"]


def test_cut_after_host_stays_diagnostic():
    expected = CONSUMERS["partial"]
    xml = pinned_xml(expected)
    with pytest.raises(NmapParseError):
        project_legacy(read_nmap(xml, PLAN))
    projection = project_fixture(xml, plan=PLAN)
    assert projection["capture"]["document_state"] == expected["document_state"]
    assert (projection["observations"]["availability"] == "available") is expected[
        "normalized_observation"
    ]
    assert projection["diagnostics"] == [
        {
            "code": expected["diagnostic"],
            "section": "document",
            "closed_hosts": expected["closed_hosts"],
        }
    ]


def test_nse_corpus_preserves_scopes_order_duplicates_and_lexical_values():
    case = CONSUMERS["nse"]
    projection = project_fixture(pinned_xml(case), plan=PLAN)
    assert projection["raw_evidence"]["stdout"]["value"]["sha256"] == case["sha256"]
    assert projection["capture"]["document_state"] == "complete"
    [host] = projection["observations"]["value"]
    [port] = host["ports"]["explicit"]
    assert (port["port"]["number"], port["state"]["value"]) == (80, "open")

    def oracle_nodes(nodes):
        return [
            {
                "table": item["key"].get("value"),
                "children": oracle_nodes(item["children"]),
            }
            if item["kind"] == "table"
            else {"key": item["key"].get("value"), "text": item["text"]}
            for item in nodes
        ]

    outcome = []
    for occurrence in projection["nse"]["value"]:
        selector = occurrence["selector"]
        row = {
            "scope": occurrence["scope"],
            "index": selector[-1]["index"],
            "id": occurrence["id"]["value"],
            "output": occurrence["output"]["value"],
        }
        assert selector[0] == {"section": "nmaprun", "index": 0}
        assert selector[-1]["section"] == "script"
        host_index = next(
            (p["index"] for p in selector if p["section"] == "host"), None
        )
        if host_index is not None:
            row["host"] = host_index
        if occurrence["scope"] == "port":
            assert [p["section"] for p in selector] == [
                "nmaprun",
                "host",
                "ports",
                "port",
                "script",
            ]
            row["port"] = [occurrence["port"]["protocol"], occurrence["port"]["number"]]
        if occurrence["children"]:
            row["children"] = oracle_nodes(occurrence["children"])
        outcome.append(row)
    assert outcome == case["canonical_occurrences"]
    assert "section_not_projected" not in {d["code"] for d in projection["diagnostics"]}


@pytest.mark.parametrize("script_count", [128, 129])
def test_nse_heavy_benchmark_workload_keeps_core_and_bounds_annotations(
    tmp_path, monkeypatch, script_count
):
    xml, ports = nse_workload(script_count)
    xml = xml.replace(b"<nmaprun>", b'<nmaprun scanner="PRIVATE_SCANNER">', 1)
    target = "192.0.2.15"
    path, grant, mission, job, receipt = prepare_archive(
        tmp_path, "nse", xml, ports, ScanObservation(target, ())
    )
    before = path.read_bytes()
    projection = project_archive(grant, mission, job, expected_receipt=receipt)
    assert projection["capture"]["document_state"] == "complete"
    [host] = projection["observations"]["value"]
    assert [
        (row["port"]["number"], row["state"]["value"])
        for row in host["ports"]["explicit"]
    ] == [(port, "open") for port in range(1, 33)]
    assert len(projection_bytes(projection)) <= 1024 * 1024
    wire = projection_bytes(public_receipt_summary(projection))
    assert b"PRIVATE_NSE_FIXTURE" not in wire and b'"nse"' not in wire
    with monkeypatch.context() as public:

        def unexpected(*_args, **_kwargs):
            pytest.fail("Public consultation materialized a private annotation")

        for constructor in ("NSEScript", "NSEElement", "NSETable", "ReportedXML"):
            public.setattr(nmap_model, constructor, unexpected)
        public.setattr(nmap_extended, "nse_script", unexpected)
        public.setattr(nmap_extended, "reported_xml", unexpected)
        assert (
            projection_bytes(
                project_archive(
                    grant, mission, job, expected_receipt=receipt, summary=True
                )
            )
            == wire
        )
    assert path.read_bytes() == before
    if script_count == 129:
        assert projection["nse"] == {
            "availability": "unavailable",
            "reason": "limit_exceeded",
        }
        assert any(
            item["code"] == "nse_script_count" for item in projection["diagnostics"]
        )
    else:
        occurrences = projection["nse"]["value"]
        assert len(occurrences) == 128
        assert [item["selector"][-1]["index"] for item in occurrences] == list(
            range(128)
        )
        assert all(
            item["scope"] == "host"
            and item["output"]["value"] == "PRIVATE_NSE_FIXTURE"
            and [(child["key"]["value"], child["text"]) for child in item["children"]]
            == [("duplicate", "x" * 448)] * 8
            for item in occurrences
        )


@pytest.mark.parametrize("offset", [-1, 0])
def test_summary_preserves_core_budget_boundary_with_private_diagnostics(
    tmp_path, monkeypatch, offset
):
    xml, ports = nse_workload(129)
    path, grant, mission, job, receipt = prepare_archive(
        tmp_path, "limit", xml, ports, ScanObservation("192.0.2.15", ())
    )
    before = path.read_bytes()
    full = project_archive(grant, mission, job, expected_receipt=receipt)
    core = {key: value for key, value in full.items() if key != "nse"}
    size = len(projection_bytes(core))
    monkeypatch.setattr(nmap_extended, "MAX_PROJECTION", size + offset)
    private = project_archive(grant, mission, job, expected_receipt=receipt)
    public = project_archive(
        grant, mission, job, expected_receipt=receipt, summary=True
    )
    assert public == public_receipt_summary(private)
    if offset < 0:
        assert public["diagnostics"] == [
            {
                "code": "projection_bytes",
                "section": "document",
                "limit": size + offset,
                "observed": size,
            }
        ]
    else:
        assert public["observations"]["availability"] == "available"
    assert path.read_bytes() == before


def test_summary_keeps_xml_limits_in_private_subtrees(tmp_path):
    xml, ports = nse_workload(1)
    xml = xml.replace(b"x" * 448, b"x" * 4097, 1)
    _, grant, mission, job, receipt = prepare_archive(
        tmp_path, "field", xml, ports, ScanObservation("192.0.2.15", ())
    )
    private = project_archive(grant, mission, job, expected_receipt=receipt)
    public = project_archive(
        grant, mission, job, expected_receipt=receipt, summary=True
    )
    assert public == public_receipt_summary(private)
    assert public["observations"]["reason"] == "limit_exceeded"
    assert [row["code"] for row in public["diagnostics"]] == ["field_bytes"]


@pytest.mark.parametrize(
    (
        "name",
        "target",
        "tcp_ports",
        "expected_rows",
        "expected_host",
        "expected_format",
    ),
    [
        (
            "complete.xml",
            "192.0.2.15",
            (22, 80, 443),
            [(443, "open"), (22, "closed"), (80, "closed")],
            ("up", "user-set"),
            "1.05",
        ),
        (
            "translated.xml",
            "10.253.0.2",
            (443,),
            [(443, "open")],
            ("up", "user-set"),
            "1.05",
        ),
        ("no-host.xml", "192.0.2.15", (22,), [], ("unknown", None), None),
    ],
)
def test_legacy_shape_and_versions_from_typed_model(
    name, target, tcp_ports, expected_rows, expected_host, expected_format
):
    xml = (CONTRACTS.parent / name).read_bytes()
    observation, producer, format_version = project_legacy(
        read_nmap(xml, ReadPlan(target, target, tcp_ports))
    )
    assert (observation.target, observation.host_state, observation.host_reason) == (
        target,
        *expected_host,
    )
    assert [(row.port, row.state) for row in observation.ports] == expected_rows
    assert all(row.host == target for row in observation.ports)
    assert (producer, format_version) == (None, expected_format)


@pytest.mark.parametrize("signed", [False, True])
@pytest.mark.parametrize("name", ["complete", *DIVERGENCES["cases"]])
def test_direct_capture_migration(tmp_path, monkeypatch, signed, name):
    """Exercise both direct entry points with a synthetic subprocess result."""
    logical = "127.0.0.1"
    if name == "complete":
        xml = (CONTRACTS.parent / "complete.xml").read_bytes()
        xml = xml.replace(b"192.0.2.15", logical.encode())
        ports = (22, 80, 443)
        canonical = {"ports": [[443, "open"], [22, "closed"], [80, "closed"]]}
    else:
        case = DIVERGENCES["cases"][name]
        xml = pinned_xml(case).replace(TARGET.encode(), logical.encode())
        ports = PLAN.tcp_ports
        expected = case["canonical"]
        canonical = (
            {"ports": [row[:2] for row in expected["rows"]]}
            if expected["document_state"] == "complete"
            else {"error": None}
        )
    plan = ScanPlan("offline-fixture", ports, False, "Synthetic")
    if signed:
        runner, mission_id = approved(tmp_path)

        def capture():
            return runner.execute(mission_id, logical, plan)

        module = "authorized_execution"
    else:
        lab = NmapRunner(executable="fixture-only")

        def capture():
            return lab.execute(
                active_lab(),
                TargetScope(("127.0.0.1/32",)),
                logical,
                plan,
                mandate_verified=True,
            )

        module = "nmap_runner"
    prefix = f"argos.backend.attack.pentest.{module}"

    def fake_run(arguments, **options):
        assert arguments[-1] == logical and options["shell"] is False
        return CompletedProcess(arguments, 0, stdout=xml, stderr=b"")

    monkeypatch.setattr(f"{prefix}.subprocess.run", fake_run)
    if "error" in canonical:
        with pytest.raises(NmapParseError):
            capture()
    else:
        observation = capture().observation
        assert observation.target == logical
        assert [[row.port, row.state] for row in observation.ports] == canonical[
            "ports"
        ]


def test_dtd_default_never_accepts_another_address():
    case = DIVERGENCES["cases"]["implicit-addrtype"]
    plan = ReadPlan(TARGET, "192.0.2.2", PLAN.tcp_ports)
    canonical = read_nmap(pinned_xml(case), plan)
    assert canonical.state == "rejected"
    assert canonical.diagnostics[0].code == "target_mismatch"


def test_reported_xml_retains_only_selected_attributes_with_selectors():
    xml = b"""<nmaprun scanner="nmap" args="PRIVATE_COMMAND">
      <verbose level="1"/><debugging level="0"/>
      <scaninfo scanflags="SYN"/>
      <taskbegin task="Fixture task" time="010" extrainfo="PRIVATE_EXTRA"/>
      <taskprogress task="Fixture task" time="12" percent="50" remaining="03" etc="15"/>
      <taskend task="Fixture task" time="15"/>
      <host starttime="010" endtime="15" comment="PRIVATE_COMMENT">
        <status state="up" reason_ttl="64"/>
        <address addr="192.0.2.1" addrtype="ipv4"/>
        <ports><port protocol="tcp" portid="80">
          <state state="open" reason_ttl="63" reason_ip="192.0.2.2"/>
          <owner name="PRIVATE_OWNER"/>
          <service name="example" proto="rpc" rpcnum="0001" lowver="1" highver="2"
                   ostype="Example OS" devicetype="Example device"/>
        </port></ports>
        <os><portused state="open" proto="tcp" portid="80"/>
            <osmatch name="Fixture OS" line="0042" accuracy="98"/>
            <osfingerprint fingerprint="PRIVATE_FINGERPRINT"/></os>
        <smurf responses="3"/><uptime seconds="100" lastboot="reported date"/>
        <times srtt="10" rttvar="2" to="20"/>
        <tcpsequence values="PRIVATE_SEQUENCE"/>
      </host>
      <runstats><finished exit="success" summary="PRIVATE_SUMMARY"/></runstats>
      </nmaprun>"""
    projection = project_fixture(xml, plan=PLAN)
    items = projection["reported_xml"]["value"]
    assert {item["selector"][-1]["section"]: item["attributes"] for item in items} == {
        "nmaprun": {"scanner": "nmap"},
        "verbose": {"level": "1"},
        "debugging": {"level": "0"},
        "scaninfo": {"scanflags": "SYN"},
        "taskbegin": {"task": "Fixture task", "time": "010"},
        "taskprogress": {"task": "Fixture task", "remaining": "03", "etc": "15"},
        "taskend": {"task": "Fixture task", "time": "15"},
        "host": {"starttime": "010", "endtime": "15"},
        "status": {"reason_ttl": "64"},
        "state": {"reason_ttl": "63", "reason_ip": "192.0.2.2"},
        "service": {
            "proto": "rpc",
            "rpcnum": "0001",
            "lowver": "1",
            "highver": "2",
            "ostype": "Example OS",
            "devicetype": "Example device",
        },
        "portused": {"state": "open", "proto": "tcp", "portid": "80"},
        "osmatch": {"line": "0042"},
        "smurf": {"responses": "3"},
        "uptime": {"seconds": "100", "lastboot": "reported date"},
        "times": {"srtt": "10", "rttvar": "2", "to": "20"},
    }
    state = next(item for item in items if item["selector"][-1]["section"] == "state")
    assert [pos["section"] for pos in state["selector"]] == [
        "nmaprun",
        "host",
        "ports",
        "port",
        "state",
    ]
    assert {
        d["section"]
        for d in projection["diagnostics"]
        if d["code"] == "xml_extension_not_projected"
    } == {"owner", "osfingerprint", "tcpsequence"}
    assert "PRIVATE_" not in json.dumps(projection)
    assert projection["source"]["xml_sha256"] == hashlib.sha256(xml).hexdigest()


def test_nse_missing_values_and_unsupported_structure_are_distinguished():
    xml = b"""<nmaprun>
      <prescript><script><unknown>PRIVATE_IGNORED</unknown>
        <elem key="">  </elem><elem key="nested"><elem>PRIVATE_IGNORED</elem></elem>
      </script></prescript>
      <prescript><script id="" output=""/></prescript>
      <runstats><finished exit="success"/></runstats></nmaprun>"""
    result = project_fixture(xml)
    first, second = result["nse"]["value"]
    assert (
        first["id"]
        == first["output"]
        == {"availability": "unavailable", "reason": "not_reported"}
    )
    assert first["children"] == [
        {
            "kind": "elem",
            "key": {"availability": "available", "value": ""},
            "index": 1,
            "text": "  ",
        }
    ]
    assert (
        second["id"] == second["output"] == {"availability": "available", "value": ""}
    )
    assert second["selector"][-2] == {"section": "prescript", "index": 1}
    assert result["diagnostics"] == [
        {"code": "nse_structure_unsupported", "section": "nse"}
    ]
    assert "PRIVATE_IGNORED" not in json.dumps(result)


@pytest.mark.parametrize(
    ("payload", "code", "document_limited"),
    [
        (b"<script/>" * 129, "nse_script_count", False),
        (b"<script>" + b"<elem/>" * 1025 + b"</script>", "nse_node_count", False),
        (
            b"<script>" + b"<table>" * 30 + b"</table>" * 30 + b"</script>",
            "xml_depth",
            True,
        ),
        (b"<script><elem>" + b" " * 4097 + b"</elem></script>", "field_bytes", False),
        (b'<script output="' + "é".encode() * 2049 + b'"/>', "field_bytes", True),
        (
            (b'<script output="' + bytes([92]) * 4096 + b'"/>') * 128,
            "annotation_projection_bytes",
            False,
        ),
    ],
)
def test_nse_boundaries_keep_raw_identity_and_refuse_projection(
    payload, code, document_limited
):
    xml = (
        b"<nmaprun><prescript>" + payload + b"</prescript>"
        b'<host><address addr="192.0.2.1"/><ports>'
        b'<port protocol="tcp" portid="80"><state state="open"/></port>'
        b"</ports></host>"
        b'<runstats><finished exit="success"/></runstats></nmaprun>'
    )
    result = project_fixture(xml)
    assert (
        result["raw_evidence"]["stdout"]["value"]["sha256"]
        == hashlib.sha256(xml).hexdigest()
    )
    if document_limited:
        assert result["capture"]["document_state"] == "limit_exceeded"
        assert result["observations"]["reason"] == "limit_exceeded"
        assert "nse" not in result
    else:
        assert result["capture"]["document_state"] == "complete"
        [host] = result["observations"]["value"]
        [port] = host["ports"]["explicit"]
        assert port["port"]["number"] == 80 and port["state"]["value"] == "open"
        assert result["nse"] == {
            "availability": "unavailable",
            "reason": "limit_exceeded",
        }
    assert result["diagnostics"][0]["code"] == code


def test_nse_is_not_retained_as_canonical_data_from_an_interrupted_document():
    xml = pinned_xml(CONSUMERS["nse"]).split(b"<postscript>")[0]
    result = project_fixture(xml, plan=PLAN)
    assert result["observations"]["reason"] == "interrupted"
    assert "nse" not in result
    assert read_nmap(xml, PLAN).scripts == ()


@pytest.mark.parametrize(
    ("capture", "reason"),
    [
        ({"stdout_saturated": True}, "limit_exceeded"),
        ({"job_completed": False}, "interrupted"),
    ],
)
def test_complete_xml_does_not_override_terminal_capture_gates(capture, reason):
    case = CONSUMERS["nse"]
    xml = pinned_xml(case)
    original = project_fixture(xml, plan=PLAN)
    result = _read_projection(
        xml,
        plan=PLAN,
        source=original["source"],
        raw_evidence=original["raw_evidence"],
        capture={},
        **capture,
    )
    assert result["capture"]["document_state"] == "complete"
    assert (
        result["observations"]
        == result["nse"]
        == result["reported_xml"]
        == {
            "availability": "unavailable",
            "reason": reason,
        }
    )
    assert result["raw_evidence"]["stdout"]["value"]["sha256"] == case["sha256"]


def test_nse_order_and_port_provenance_across_several_containers():
    xml = b"""<nmaprun>
      <host><hostscript><script id="first"/></hostscript>
        <ports>
          <port protocol="unsupported" portid="42"><script id="ignored"/></port>
          <port protocol="tcp" portid="443"><script id="second"/></port>
        </ports>
        <ports><port protocol="udp" portid="53"><script id="third"/></port></ports>
      </host>
      <host><ports><port protocol="tcp" portid="22"><script id="fourth"/>
      </port></ports></host>
      <runstats><finished exit="success"/></runstats></nmaprun>"""
    first, second, third, fourth = project_fixture(xml)["nse"]["value"]
    assert [row["id"]["value"] for row in (first, second, third, fourth)] == [
        "first",
        "second",
        "third",
        "fourth",
    ]
    assert [
        (row["port"]["protocol"], row["port"]["number"])
        for row in (second, third, fourth)
    ] == [("tcp", 443), ("udp", 53), ("tcp", 22)]
    assert second["selector"][-2] == {"section": "port", "index": 1}
    assert third["selector"][-3] == {"section": "ports", "index": 1}
    assert fourth["selector"][1] == {"section": "host", "index": 1}


def test_reported_xml_count_is_bounded():
    xml = (
        b"<nmaprun>"
        + b'<verbose level="1"/>' * 513
        + b'<runstats><finished exit="success"/></runstats></nmaprun>'
    )
    result = project_fixture(xml)
    assert result["diagnostics"] == [
        {"section": "reported_xml", "code": "reported_xml_count"}
    ]
    assert result["observations"] == {"availability": "available", "value": []}
    assert result["reported_xml"] == {
        "availability": "unavailable",
        "reason": "limit_exceeded",
    }
