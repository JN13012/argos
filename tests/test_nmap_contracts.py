"""Offline baseline and independent acceptance vectors for the reader migration."""

import hashlib
import json
from pathlib import Path

import pytest
from argos.backend.attack.pentest.nmap_extended import ReadPlan, project_fixture
from argos.backend.attack.pentest.nmap_model import Document
from argos.backend.attack.pentest.nmap_parser import (
    NmapParseError,
    parse_nmap_capture,
    parse_nmap_xml,
)
from argos.backend.attack.pentest.nmap_projection import project_legacy
from argos.backend.attack.pentest.nmap_reader import read_nmap

CONTRACTS = Path(__file__).parent / "fixtures" / "nmap_qualification" / "contracts"
DIVERGENCES = json.loads((CONTRACTS / "divergences.json").read_text())
CONSUMERS = json.loads((CONTRACTS / "consumers.json").read_text())
TARGET = DIVERGENCES["target"]
PLAN = ReadPlan(TARGET, TARGET, tuple(DIVERGENCES["tcp_ports"]))


def pinned_xml(case):
    content = (CONTRACTS / case["file"]).read_bytes()
    assert hashlib.sha256(content).hexdigest() == case["sha256"]
    return content


@pytest.mark.parametrize("name", DIVERGENCES["cases"])
def test_baseline_and_canonical_contract(name):
    case = DIVERGENCES["cases"][name]
    xml = pinned_xml(case)
    historical = case["legacy_at_base"]
    if "error" in historical:
        with pytest.raises(NmapParseError) as error:
            parse_nmap_xml(xml, TARGET, PLAN.tcp_ports)
        assert str(error.value) == historical["error"]
    else:
        legacy = parse_nmap_xml(xml, TARGET, PLAN.tcp_ports)
        assert [[p.port, p.state] for p in legacy.ports] == historical["ports"]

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
    assert observed["reader_version"] == 2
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
        parse_nmap_xml(xml, TARGET, PLAN.tcp_ports)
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


def test_nse_corpus_keeps_raw_identity_and_current_projection_omits_text():
    case = CONSUMERS["nse"]
    projection = project_fixture(pinned_xml(case), plan=PLAN)
    assert projection["raw_evidence"]["stdout"]["value"]["sha256"] == case["sha256"]
    assert projection["capture"]["document_state"] == "complete"
    [host] = projection["observations"]["value"]
    [port] = host["ports"]["explicit"]
    assert (port["port"]["number"], port["state"]["value"]) == (80, "open")
    serialized = json.dumps(projection)
    for occurrence in case["canonical_occurrences"]:
        assert occurrence["id"] not in serialized
    assert "private & inert" not in serialized
    assert "<inert>" not in serialized


@pytest.mark.parametrize(
    ("name", "target", "tcp_ports"),
    [
        ("complete.xml", "192.0.2.15", (22, 80, 443)),
        ("translated.xml", "10.253.0.2", (443,)),
        ("no-host.xml", "192.0.2.15", (22,)),
    ],
)
def test_legacy_shape_and_versions_from_typed_model(name, target, tcp_ports):
    xml = (CONTRACTS.parent / name).read_bytes()
    assert project_legacy(read_nmap(xml, ReadPlan(target, target, tcp_ports))) == (
        parse_nmap_capture(xml, target, tcp_ports)
    )


def test_dtd_default_never_accepts_another_address():
    case = DIVERGENCES["cases"]["implicit-addrtype"]
    plan = ReadPlan(TARGET, "192.0.2.2", PLAN.tcp_ports)
    canonical = read_nmap(pinned_xml(case), plan)
    assert canonical.state == "rejected"
    assert canonical.diagnostics[0].code == "target_mismatch"
