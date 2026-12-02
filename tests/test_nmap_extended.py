"""Offline vectors for the canonical Nmap reader and owner archive compatibility."""

import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from argos.backend.attack.pentest.evidence_store import (
    CaptureMetadata,
    EvidenceIntegrityError,
)
from argos.backend.attack.pentest.execution_manager import JobState
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.models import PortObservation, ScanObservation
from argos.backend.attack.pentest.nmap_extended import (
    ReadPlan,
    project_archive,
    project_fixture,
    project_mission,
)
from argos.backend.attack.pentest.nmap_parser import MAX_XML_BYTES, parse_nmap_xml
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.lifecycle.inventory import inspect
from argos.backend.core.observability.journal import ArchiveGrant, read_page
from argos.backend.lifecycle import read_inventory

from test_job_store import request, running, terminal
from test_nmap_contracts import CONSUMERS, pinned_xml
from test_nmap_contracts import TARGET as CONTRACT_TARGET

FIXTURES = Path(__file__).parent / "fixtures" / "nmap_qualification"
PINNED = json.loads((FIXTURES / "extended_manifest.json").read_text())
TARGET = "192.0.2.15"
PLAN = ReadPlan(TARGET, TARGET, (22, 80, 443))
END = b'<runstats><finished exit="success"/></runstats></nmaprun>'


@pytest.mark.parametrize(
    ("name", "state", "diagnostic"),
    [
        ("complete.xml", "complete", None),
        ("extended_v1.xml", "complete", "section_not_projected"),
        ("missing-data.xml", "complete", None),
        ("translated.xml", "complete", None),
        ("no-host.xml", "complete", None),
        ("host-timeout.xml", "incomplete", "host_timeout"),
        ("missing-exit.xml", "incomplete", "explicit_success_required"),
        ("missing-finished.xml", "incomplete", "explicit_success_required"),
        ("tool-error.xml", "incomplete", "explicit_success_required"),
        ("truncated.xml", "incomplete", "xml_incomplete"),
        ("wrong-root.xml", "rejected", "unexpected_root"),
        ("invalid-address.xml", "rejected", "invalid_address"),
    ],
)
def test_pinned_oracle(name, state, diagnostic):
    content = (FIXTURES / name).read_bytes()
    assert hashlib.sha256(content).hexdigest() == PINNED["xml"][name]
    result = project_fixture(content)
    assert result["source"]["xml_sha256"] == PINNED["xml"][name]
    assert result["capture"]["document_state"] == state
    assert (result["observations"]["availability"] == "available") is (
        state == "complete"
    )
    if diagnostic is not None:
        assert diagnostic in {item["code"] for item in result["diagnostics"]}
    else:
        assert result["diagnostics"] == []


def test_independent_extended_values():
    result = project_fixture(
        (FIXTURES / "extended_v1.xml").read_bytes(), kind="external"
    )
    assert result["source"]["kind"] == "external"
    assert {"job_id", "receipt_sha256", "mission_id"}.isdisjoint(result["source"])
    assert result["capture"]["xml_format"]["value"] == "1.05"
    producer = result["capture"]["producer"]["value"]
    assert producer["host_counts"]["value"]["up"]["value"] == 0
    assert producer["progress"][0]["percent"]["value"] == {
        "decimal": "0",
        "unit": "percent",
    }
    assert producer["finished"]["value"]["elapsed"]["value"] == {
        "decimal": "1.25",
        "unit": "seconds",
    }
    assert {d["code"] for d in result["diagnostics"]} == {
        "inconsistent_host_counters",
        "section_not_projected",
    }
    [host] = result["observations"]["value"]
    assert host["status"]["value"]["state"]["value"] == "unknown"
    assert [(a["family"], a["value"]) for a in host["addresses"]] == [
        ("ipv4", TARGET),
        ("ipv6", "2001:db8::15"),
        ("mac", "02:00:00:00:00:15"),
    ]
    assert [(n["type"], n["name"]["value"]) for n in host["names"]] == [
        ("user", "device.invalid"),
        ("PTR", "alias.invalid"),
    ]
    assert host["ports"]["aggregates"][0]["count"]["value"] == 0
    tcp, udp, sctp, ip = host["ports"]["explicit"]
    assert [p["port"]["protocol"] for p in (tcp, udp, sctp, ip)] == [
        "tcp",
        "udp",
        "sctp",
        "ip",
    ]
    assert ip["port"] == {"protocol": "ip", "number": 0, "kind": "ip_protocol"}
    assert udp["state"]["value"] == "unknown"
    assert sctp["state"] == {"availability": "unavailable", "reason": "not_reported"}
    service = tcp["service"]["value"]
    assert service["confidence"]["value"] == 10
    assert [
        service[k]["value"]
        for k in ("name", "product", "version", "method", "hostname")
    ] == ["https", "Example Web", "2.4", "probed", "service.invalid"]
    assert [(p["syntax"], p["value"]) for p in service["cpes"]] == [
        ("uri_binding", "cpe:/a:example:web:2.4"),
        ("formatted_2_3", "cpe:2.3:a:example:web:2.4:*:*:*:*:*:*:*"),
    ]
    assert [
        (x["name"]["value"], x["accuracy_percent"]["value"])
        for x in host["os_candidates"]
    ] == [("Example One", 98), ("Example Two", 95)]
    assert (
        host["os_candidates"][0]["classes"][0]["cpes"][0]["value"]
        == "cpe:/o:example:os:1"
    )
    trace = host["topology"]["trace"]["value"]
    assert trace["hops"][0]["address"]["value"] == "198.51.100.1"
    assert trace["hops"][0]["rtt"]["value"]["decimal"] == "1.25"
    assert trace["hops"][1]["rtt"]["availability"] == "unavailable"


def test_tcp_parity_and_aggregate_provenance():
    xml = (FIXTURES / "complete.xml").read_bytes()
    observed = parse_nmap_xml(xml, TARGET, PLAN.tcp_ports)
    [host] = project_fixture(xml, plan=PLAN)["observations"]["value"]
    ports = host["ports"]
    assert {
        p["port"]["number"]: p["state"]["value"]
        for p in ports["explicit"] + ports["attributed"]
    } == {p.port: p.state for p in observed.ports}
    assert ports["explicit"][0]["state"]["provenance"]["kind"] == "explicit"
    assert [p["port"]["number"] for p in ports["attributed"]] == [22, 80]
    for p in ports["attributed"]:
        assert p["state"]["provenance"] == {
            "kind": "aggregate_inferred",
            "selector": {"section": "extraports", "index": 0},
            "rule": "single_exact_aggregate",
            "rule_version": 1,
            "plan_sha256": PLAN.sha256,
            "excluded_explicit_ports": [443],
        }


@pytest.mark.parametrize(
    "conflict",
    [
        b'<extrareasons reason="synthetic" proto="udp" count="2"/>',
        b'<extrareasons reason="synthetic" proto="tcp" count="1"/>',
        b'<extrareasons reason="synthetic" proto="tcp" ports="22,81" count="2"/>',
    ],
)
def test_conflicting_aggregate_leaves_ports_unresolved(conflict):
    xml = (FIXTURES / "complete.xml").read_bytes()
    xml = xml.replace(b'count="2"/>', b'count="2">' + conflict + b"</extraports>")
    [host] = project_fixture(xml, plan=PLAN)["observations"]["value"]
    assert host["ports"]["attributed"] == []
    assert host["ports"]["unresolved"]["value"] == [22, 80]


def test_two_aggregates_and_missing_state_remain_explicit():
    target = "2001:db8::15"
    xml = (FIXTURES / "missing-data.xml").read_bytes()
    [host] = project_fixture(xml, plan=ReadPlan(target, target, (22, 80, 443, 8443)))[
        "observations"
    ]["value"]
    assert host["ports"]["unresolved"]["value"] == [80, 8443]
    assert host["ports"]["explicit"][1]["state"]["reason"] == "not_reported"


def test_complete_host_before_cut_stays_diagnostic():
    prefix = b'<nmaprun><host><address addr="192.0.2.15"/></host>'
    result = project_fixture(prefix)
    assert result["diagnostics"] == [
        {"code": "xml_incomplete", "section": "document", "closed_hosts": 1}
    ]
    assert result["observations"] == {
        "availability": "unavailable",
        "reason": "interrupted",
    }


def document(body):
    return b"<nmaprun>" + body + END


@pytest.mark.parametrize(
    ("xml", "code"),
    [
        (b"<nmaprun>" + b" " * MAX_XML_BYTES, "input_bytes"),
        (document(b"<x>" * 32 + b"</x>" * 32), "xml_depth"),
        (
            document(
                b"<x " + b" ".join(f'a{i}="v"'.encode() for i in range(33)) + b"/>"
            ),
            "xml_attributes",
        ),
        (document(b"<x/>" * 50_000), "xml_elements"),
        (document(b"<host/>" * 17), "host_count"),
        (
            document(
                b"<host><hostnames>"
                + b'<hostname name="x.invalid"/>' * 33
                + b"</hostnames></host>"
            ),
            "host_name_count",
        ),
        (
            document(b"<host><os>" + b"<osmatch/>" * 17 + b"</os></host>"),
            "os_match_count",
        ),
        (document(b"<host><trace>" + b"<hop/>" * 65 + b"</trace></host>"), "hop_count"),
        (
            document(
                b"<host><ports>"
                + b'<port protocol="tcp" portid="443"><service>'
                + b"<cpe>x</cpe>" * 33
                + b"</service></port></ports></host>"
            ),
            "cpe_count",
        ),
        (
            document(
                b"<host><ports>"
                + b'<port protocol="tcp" portid="1"/>' * 1025
                + b"</ports></host>"
            ),
            "port_record_count",
        ),
        (document(b'<x a="' + b"x" * 4097 + b'"/>'), "field_bytes"),
        (document(b"<x>" + b" " * 16383 + b"x</x>"), "field_bytes"),
        (
            document(
                b"<host><ports>"
                + b"".join(
                    b'<port protocol="tcp" portid="'
                    + str(p).encode()
                    + b'"><service product="'
                    + b"z" * 4096
                    + b'"/></port>'
                    for p in range(1, 257)
                )
                + b"</ports></host>"
            ),
            "projection_bytes",
        ),
        (
            b'<!DOCTYPE nmaprun SYSTEM "file:///synthetic">' + document(b""),
            "forbidden_declaration",
        ),
        (
            b'<!DOCTYPE nmaprun [<!ENTITY x "fixture">]>' + document(b""),
            "forbidden_declaration",
        ),
        (
            document(
                b'<xi:include xmlns:xi="http://www.w3.org/2001/XInclude" '
                b'href="fixture"/>'
            ),
            "forbidden_xinclude",
        ),
        (
            b'<?xml version="1.0" encoding="ISO-8859-1"?>' + document(b""),
            "unsupported_encoding",
        ),
    ],
)
def test_limits_and_external_references(xml, code):
    result = project_fixture(xml)
    assert result["diagnostics"][0]["code"] == code
    assert result["observations"]["availability"] == "unavailable"


@pytest.mark.parametrize(
    ("tail", "code"),
    [
        (b"<verbose/>", "data_after_completion"),
        (b"<other>" + "é".encode() * 2049 + b"</other>", "field_bytes"),
        (
            b'<other><xi:include xmlns:xi="http://www.w3.org/2001/XInclude"/></other>',
            "forbidden_xinclude",
        ),
    ],
)
def test_pruned_sections_keep_structure_and_completion_checks(tail, code):
    xml = (
        b"<nmaprun><ignored/><another/>"
        b'<runstats><finished exit="success"/></runstats>' + tail + b"</nmaprun>"
    )
    result = project_fixture(xml)
    assert result["diagnostics"][0]["code"] == code
    assert result["observations"]["availability"] == "unavailable"


def test_pruned_sections_preserve_selectors_and_raw_provenance():
    xml = (
        b"<nmaprun><verbose/><ignored><host/></ignored>"
        b'<host><address addr="192.0.2.1" addrtype="ipv4"/></host>'
        b"<another><host/></another>"
        b'<host><address addr="192.0.2.2" addrtype="ipv4"/><ports>'
        b'<port protocol="tcp" portid="443"><state state="open"/></port>'
        b"</ports></host>" + END
    )
    result = project_fixture(xml)
    assert result["source"]["xml_sha256"] == hashlib.sha256(xml).hexdigest()
    assert result["capture"]["document_state"] == "complete"
    assert result["diagnostics"] == [
        {"code": "section_not_projected", "section": "document"}
    ]
    first, second = result["observations"]["value"]
    assert first["selector"] == {"section": "host", "index": 0}
    assert second["selector"] == {"section": "host", "index": 1}
    assert [host["addresses"][0]["value"] for host in (first, second)] == [
        "192.0.2.1",
        "192.0.2.2",
    ]
    [port] = second["ports"]["explicit"]
    assert port["state"]["provenance"] == {
        "kind": "explicit",
        "selector": {"section": "port", "index": 0},
    }


def test_boundary_values_and_inert_stylesheet():
    xml = document(b"<x>" * 31 + b"x" * 4096 + b"</x>" * 31)
    assert project_fixture(xml)["capture"]["document_state"] == "complete"
    xml = b'<?xml-stylesheet href="file:///synthetic"?>' + document(b"")
    assert project_fixture(xml)["observations"] == {
        "availability": "available",
        "value": [],
    }


@pytest.mark.parametrize(
    ("xml", "diagnostic"),
    [
        (document(b'<host><address addr="192.0.2.16"/></host>'), "target_mismatch"),
        (
            document(
                b'<host><address addr="192.0.2.15"/><ports>'
                b'<port protocol="tcp" portid="23"/></ports></host>'
            ),
            "port_outside_plan",
        ),
        (
            document(
                b'<host><address addr="192.0.2.15"/><ports>'
                b'<port protocol="udp" portid="22"/></ports></host>'
            ),
            "port_outside_plan",
        ),
        (
            document(
                b'<host><address addr="192.0.2.15"/><ports>'
                b'<port protocol="tcp" portid="22"/><port protocol="tcp" portid="22"/>'
                b"</ports></host>"
            ),
            "duplicate_port",
        ),
    ],
)
def test_independent_plan_rejects_mismatches(xml, diagnostic):
    result = project_fixture(xml, plan=PLAN)
    assert result["diagnostics"][0]["code"] == diagnostic
    assert result["observations"]["availability"] == "unavailable"


@pytest.mark.parametrize(
    "case", ["legacy", "legacy_populated", "capture", "partial", "missing", "saturated"]
)
def test_scoped_read_only_archive_reuses_the_original_receipt(tmp_path, case):
    database = tmp_path / "jobs.sqlite3"
    pending = replace(
        request(),
        id=UUID(int=1),
        mission_id=UUID(int=2),
        submitted_at=datetime(2024, 1, 1, tzinfo=UTC),
    )
    historical = CONSUMERS["historical_receipt"]
    if case == "legacy_populated":
        pending = replace(pending, target_ip=CONTRACT_TARGET)
    done, evidence = terminal(
        running(pending),
        JobState.TIMED_OUT if case in {"partial", "missing"} else JobState.COMPLETED,
    )
    plan = ScanPlan(evidence.phase, (443,), False, "Synthetic")
    profile: dict[str, object] | None = None
    if case in {"capture", "saturated"}:
        xml = (FIXTURES / "translated.xml").read_bytes()
        args = ("synthetic", "10.253.0.2")
        profile = dict(
            job_id=str(pending.id),
            mission_id=str(pending.mission_id),
            ports=[443],
            connect_ip=args[-1],
            target_ip=pending.target_ip,
        )
        evidence = replace(
            evidence,
            stdout_xml=xml,
            arguments=args,
            capture=CaptureMetadata(
                stdout_bytes=len(xml),
                stderr_bytes=0,
                stdout_limit_reached=case == "saturated",
                stderr_limit_reached=False,
                parser_revision=1,
            ),
        )
    elif case in {"partial", "missing"}:
        evidence = replace(
            evidence,
            stdout_xml=(
                (FIXTURES / "truncated.xml").read_bytes() if case == "partial" else None
            ),
        )
    elif case == "legacy_populated":
        plan = replace(plan, ports=(80,))
        observation = historical["observation"]
        evidence = replace(
            evidence,
            arguments=("synthetic-nmap", CONTRACT_TARGET),
            stdout_xml=pinned_xml(historical),
            observation=ScanObservation(
                observation["target"],
                tuple(PortObservation(**port) for port in observation["ports"]),
                observation["host_state"],
                observation["host_reason"],
            ),
        )
    with JobStore(database) as jobs:
        jobs.create(pending, plan, isolation_profile=profile)
        jobs.advance(running(pending))
        jobs.advance(done, evidence=evidence)
        _, original = jobs.read_verified(pending.id)
    assert original is not None
    if case in {"legacy", "legacy_populated"}:
        with closing(sqlite3.connect(database)) as conn, conn:
            if case == "legacy_populated":
                row = conn.execute(
                    "SELECT observations_json FROM pentest_scan_evidence"
                ).fetchone()
                assert (
                    hashlib.sha256(row[0].encode()).hexdigest()
                    == historical["observation_sha256"]
                )
                assert json.loads(row[0]) == historical["observation"]
            for column in (
                "authorization_id",
                "authorization_sha256",
                "capture_json",
                "capture_sha256",
            ):
                conn.execute(f"ALTER TABLE pentest_scan_evidence DROP COLUMN {column}")
    database.chmod(0o600)
    grant = ArchiveGrant(
        tmp_path, Path(database.name), uuid4(), frozenset({pending.mission_id, uuid4()})
    )
    baseline = database.read_bytes()
    page = read_page(grant, pending.mission_id, (PENTEST,))
    inventory = inspect(
        tmp_path,
        read_inventory,
        selected=(Path(database.name),),
        mission=pending.mission_id,
    )
    if case == "legacy_populated":
        receipt = historical["record_sha256"]
        plan_sha = historical["read_plan_sha256"]
    else:
        receipt = PINNED["archive_receipts"][case]
        plan_sha = PINNED["read_plans"][case]
    assert original.receipt.record_sha256 == receipt
    result = project_archive(
        grant, pending.mission_id, pending.id, expected_receipt=receipt
    )
    assert result == project_archive(
        grant, pending.mission_id, pending.id, expected_receipt=receipt
    )
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        live = project_mission(
            db, "live", pending.mission_id, pending.id, expected_receipt=receipt
        )
    archived_source = result["source"]
    assert live == {
        **result,
        "source": {
            **{k: v for k, v in archived_source.items() if k != "archive_id"},
            "source_id": "live",
        },
    }
    assert result["source"]["receipt_sha256"] == receipt
    assert result["source"]["xml_sha256"] == original.receipt.xml_sha256
    assert result["source"]["read_plan"]["sha256"] == plan_sha
    if case == "legacy_populated":
        assert result["diagnostics"][0]["code"] == "data_after_completion"
    if case == "partial":
        assert result["observations"]["reason"] == "interrupted"
    if case == "missing":
        assert result["observations"]["reason"] == "historical_missing"
    if case == "saturated":
        assert result["observations"]["reason"] == "limit_exceeded"
    assert result["observations"]["availability"] == (
        "available" if case == "capture" else "unavailable"
    )
    if case == "capture":
        assert result["source"]["read_plan"]["logical_ip"] == "127.0.0.1"
        assert result["source"]["read_plan"]["effective_ip"] == "10.253.0.2"
    assert any(
        ref.sha256 == receipt for event in page.events for _, ref in event.references
    )
    assert any(entry.content_sha256 == receipt for entry in inventory.entries)
    assert page == read_page(grant, pending.mission_id, (PENTEST,))
    assert inventory == inspect(
        tmp_path,
        read_inventory,
        selected=(Path(database.name),),
        mission=pending.mission_id,
    )
    [other] = grant.missions - {pending.mission_id}
    for owner in (other, uuid4()):
        with pytest.raises(PermissionError):
            project_archive(grant, owner, pending.id)
    with pytest.raises(EvidenceIntegrityError, match="reference differs"):
        project_archive(
            grant, pending.mission_id, pending.id, expected_receipt="0" * 64
        )
    assert database.read_bytes() == baseline
    assert not list(tmp_path.glob("jobs.sqlite3-*"))
    with closing(sqlite3.connect(database)) as conn, conn:
        conn.execute("UPDATE pentest_scan_evidence SET stdout_xml=?", (b"tampered",))
    with pytest.raises(EvidenceIntegrityError):
        project_archive(grant, pending.mission_id, pending.id)
