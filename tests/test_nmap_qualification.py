"""Offline qualification against manually specified XML expectations."""

from pathlib import Path

import pytest
from argos.backend.attack.pentest.models import PortObservation, ScanObservation
from argos.backend.attack.pentest.nmap_contract import NmapParseError
from argos.backend.attack.pentest.nmap_model import ReadPlan
from argos.backend.attack.pentest.nmap_projection import project_legacy
from argos.backend.attack.pentest.nmap_reader import read_nmap

FIXTURES = Path(__file__).parent / "fixtures" / "nmap_qualification"
IPV4 = "192.0.2.15"
IPV6 = "2001:db8::15"


def capture_observation(
    xml: bytes, target: str, ports: tuple[int, ...]
) -> ScanObservation:
    return project_legacy(read_nmap(xml, ReadPlan(target, target, ports)))[0]


def test_complete_observation_and_exact_aggregate() -> None:
    result = capture_observation(
        (FIXTURES / "complete.xml").read_bytes(), IPV4, (22, 80, 443)
    )
    expected = {
        22: PortObservation(IPV4, 22, "tcp", "closed"),
        80: PortObservation(IPV4, 80, "tcp", "closed"),
        443: PortObservation(
            IPV4,
            443,
            "tcp",
            "open",
            service="https",
            version="2.4",
            product="Example Server",
            extra_info="A & B",
            tunnel="ssl",
            service_method="probed",
            service_confidence=10,
            reason="syn-ack",
        ),
    }
    assert len(result.ports) == 3
    assert {observation.port: observation for observation in result.ports} == expected
    assert result.open_tcp_ports == frozenset({443})
    assert (result.target, result.host_state, result.host_reason) == (
        IPV4,
        "up",
        "user-set",
    )


def test_missing_data_does_not_invent_service_or_disambiguate_ports() -> None:
    result = capture_observation(
        (FIXTURES / "missing-data.xml").read_bytes(), IPV6, (22, 80, 443, 8443)
    )
    assert result == ScanObservation(
        IPV6,
        (
            PortObservation(IPV6, 22, "tcp", "open"),
            PortObservation(IPV6, 443, "tcp", "unknown"),
        ),
    )


def test_explicit_success_without_host_has_no_port_observation() -> None:
    assert capture_observation(
        (FIXTURES / "no-host.xml").read_bytes(), IPV4, (22,)
    ) == ScanObservation(IPV4, ())


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("host-timeout", "host timeout"),
        ("tool-error", "incomplete"),
        ("truncated", "Invalid Nmap XML"),
        ("wrong-root", "Unexpected XML root"),
    ],
)
def test_reject_incomplete_or_wrong_document(name: str, message: str) -> None:
    with pytest.raises(NmapParseError, match=message):
        capture_observation((FIXTURES / f"{name}.xml").read_bytes(), IPV4, (22,))


@pytest.mark.parametrize("name", ["missing-finished", "missing-exit"])
def test_require_explicit_success_for_a_fresh_capture(name: str) -> None:
    with pytest.raises(NmapParseError, match="incomplete"):
        capture_observation((FIXTURES / f"{name}.xml").read_bytes(), IPV4, (22,))


def test_malformed_address_uses_parser_error_contract() -> None:
    with pytest.raises(NmapParseError, match="Invalid host address"):
        capture_observation(
            (FIXTURES / "invalid-address.xml").read_bytes(), IPV4, (22,)
        )


@pytest.mark.parametrize("attribute", [b'portid="443"', b'conf="10"'])
def test_oversized_numeric_fields_use_parser_error_contract(attribute: bytes) -> None:
    xml = (FIXTURES / "complete.xml").read_bytes()
    field = attribute.split(b"=")[0]
    xml = xml.replace(attribute, field + b'="' + b"9" * 5000 + b'"')
    with pytest.raises(NmapParseError):
        capture_observation(xml, IPV4, (22, 80, 443))
