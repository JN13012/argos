"""Offline baseline and independent acceptance vectors for the reader migration."""

import hashlib
import json
from pathlib import Path

import pytest
from argos.backend.attack.pentest.nmap_extended import ReadPlan, project_fixture
from argos.backend.attack.pentest.nmap_parser import NmapParseError, parse_nmap_xml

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
