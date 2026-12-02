"""Canonical Nmap capture observations for the offline application map."""

from dataclasses import dataclass

from argos.backend.attack.pentest.nmap_model import Document, ReadPlan
from argos.backend.attack.pentest.nmap_reader import read_nmap
from argos.backend.attack.pentest.nmap_receipt import capture_read_plan

from .fingerprint import MAX_NETWORK_JOBS, EvidenceReference, NetworkFingerprints
from .network import network_evidence


@dataclass(frozen=True)
class PortClaim:
    source: EvidenceReference
    address: str
    number: int
    state: str | None
    status: str
    provenance: dict
    service: str | None = None
    service_status: str = "unknown"


@dataclass(frozen=True)
class MappingNetwork:
    fingerprints: NetworkFingerprints
    claims: list[PortClaim]
    exposed: set[tuple[str, int]]
    limitations: set[str]


def _claims(document: Document, plan: ReadPlan, ref: EvidenceReference):
    # A capture with an expected plan represents at most one verified host.
    for host_index, host in enumerate(document.hosts):
        for port in host.ports.explicit:
            known = port.state not in {None, "unknown"}
            yield PortClaim(
                ref,
                plan.logical_ip,
                port.number,
                port.state if known else None,
                "observed" if known else "unknown",
                {
                    "kind": "explicit",
                    "host": host_index,
                    "port": port.index,
                    **(
                        {
                            "reason": "unsupported"
                            if port.unsupported_state
                            else "not_reported"
                            if port.state is None
                            else "reported_unknown"
                        }
                        if not known
                        else {}
                    ),
                },
                port.service.name if port.state == "open" and port.service else None,
                "observed"
                if port.service and port.service.method == "probed"
                else "inferred",
            )
        if (group := host.ports.attribution) is not None:
            provenance = {
                "kind": "aggregate_inferred",
                "host": host_index,
                "extraports": 0,
                "rule": "single_exact_aggregate",
                "plan_sha256": group.plan_sha256,
            }
            for number in group.numbers:
                yield PortClaim(
                    ref, plan.logical_ip, number, group.state, "inferred", provenance
                )
        for number in host.ports.unresolved or ():
            yield PortClaim(
                ref,
                plan.logical_ip,
                number,
                None,
                "unknown",
                {
                    "kind": "unavailable",
                    "host": host_index,
                    "reason": "unresolved_ports",
                },
            )


def _exposure_keys(claims: list[PortClaim]) -> set[tuple[str, int]]:
    known: dict[tuple[str, int], set[str]] = {}
    open_ports = set()
    for claim in claims:
        key = (claim.address, claim.number)
        if claim.state is not None:
            known.setdefault(key, set()).add(claim.state)
        if claim.state == "open" and claim.status == "observed":
            open_ports.add(key)
    return {key for key in open_ports if known[key] == {"open"}}


def read_mapping_network(database, run_id) -> MappingNetwork:
    claims: list[PortClaim] = []
    limitations = set()
    historical = {}
    decoded = set()
    with network_evidence(database, run_id) as (run, stages, jobs):
        if len(run["stages"]) > MAX_NETWORK_JOBS:
            raise ValueError("Network observation limit")
        if any(stage["state"] != "completed" for stage in run["stages"]):
            limitations.add("nmap_job_incomplete")
        for stage, stored, proof in stages:
            if proof is None:
                continue
            record = proof.record
            ref = EvidenceReference(
                "nmap", stage["job_id"], run["mission_id"], proof.receipt.record_sha256
            )
            if stage["state"] != "completed":
                if stage.get("evidence_sha256"):
                    historical.setdefault(ref, ())
                continue
            if ref in decoded:
                continue
            decoded.add(ref)
            # Completed stages already carry verified observations.
            assert record.observation is not None
            historical[ref] = record.observation.ports
            capture = record.capture
            if capture is not None and capture.stdout_limit_reached is True:
                limitations.add("nmap_capture_saturated")
                continue
            plan = capture_read_plan(
                stored, proof, jobs.isolation_profile(stored.snapshot.id)
            )
            document = read_nmap(record.stdout_xml, plan)
            if document.state != "complete":
                limitations.add(f"nmap_xml_{document.state}")
                continue
            if not document.hosts:
                limitations.add("nmap_no_host_reported")
            claims.extend(_claims(document, plan, ref))
    exposed = _exposure_keys(claims)
    # Keep historical fingerprint inputs eligible only at the same proven endpoints.
    # Canonical annotations and new service claims do not feed discovery or planning.
    permitted = {
        (claim.source, claim.address, claim.number)
        for claim in claims
        if claim.state == "open" and (claim.address, claim.number) in exposed
    }
    fingerprints = NetworkFingerprints(
        run["status"],
        tuple(
            (
                ref,
                tuple(
                    port
                    for port in ports
                    if port.protocol == "tcp"
                    and (ref, port.host, port.port) in permitted
                ),
            )
            for ref, ports in historical.items()
        ),
    )
    return MappingNetwork(fingerprints, claims, exposed, limitations)


def map_network(graph, network: MappingNetwork, bindings, asset_sources, source_keys):
    for claim in network.claims:
        source = source_keys[(claim.source.kind, claim.source.id)]
        host = graph.node("host", claim.address, source)
        address = f"[{claim.address}]" if ":" in claim.address else claim.address
        key = f"tcp://{address}:{claim.number}"
        asset_sources.setdefault(key, set()).add(source)
        service = graph.node(
            "service",
            key,
            source,
            claim.status,
            port=claim.number,
            protocol="tcp",
            port_state=claim.state,
            port_provenance=claim.provenance,
        )
        if claim.service:
            graph.node(
                "service",
                key,
                source,
                claim.service_status,
                reported_service=claim.service,
            )
        if claim.state == "open" and (claim.address, claim.number) in network.exposed:
            graph.edge("exposes", host, service, source)
            for origin, http_source in bindings.get((claim.address, claim.number), []):
                web_service = graph.node("service", origin, http_source)
                graph.edge("network_endpoint", web_service, service, source, "inferred")
                graph.edge(
                    "network_endpoint", web_service, service, http_source, "inferred"
                )
