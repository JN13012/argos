"""Known application fixtures and independent assertions; oracle stays test-only."""

import json
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

import pytest
from argos.backend.attack.recon.application_graph import ApplicationGraph
from argos.backend.attack.recon.application_mapping import (
    application_report,
    import_document,
    map_application,
    query_application,
)
from argos.backend.attack.recon.store import ReconStore
from argos.backend.attack.web.contracts import WebRequest
from argos.backend.attack.web.receipts import WebIntegrityError, canonical, receipt
from argos.backend.attack.web.store import WebStore
from argos.backend.attack.web.transport import HTTPExchange
from argos.backend.core.mission_store import MissionStore

from test_nmap_contracts import CONSUMERS, TARGET, pinned_xml
from test_web_runtime import setup as setup

REFERENCE = (
    Path(__file__).resolve().parents[1]
    / "benchmarks/recon_v2/reliability_reference.json"
)


def collect_responses(setup, responses):
    runtime, mid, worker, _, _ = setup()
    with runtime:
        for path, media, body, headers, status in responses:
            worker.response = HTTPExchange(
                "completed",
                None,
                status,
                (("Content-Type", media), *headers),
                body,
                True,
            )
            rid = runtime.submit(WebRequest(mid, "http://target" + path))
            assert runtime.run(rid).state == "completed"
    with MissionStore(runtime.database) as missions:
        missions.revoke(mid)
    return runtime, mid, worker


def node(value, kind, key):
    return next(n for n in value["nodes"] if n["kind"] == kind and n["key"] == key)


def assert_integrity(value):
    ids = {n["id"] for n in value["nodes"]}
    sources = {r["source_id"] for r in value["sources"]}
    assert len(ids) == len(value["nodes"])
    assert len({e["id"] for e in value["relations"]}) == len(value["relations"])
    assert all(e["source"] in ids and e["target"] in ids for e in value["relations"])
    assert all(
        item["evidence"] and set(item["evidence"]) <= sources
        for item in [*value["nodes"], *value["relations"]]
    )
    assert all(
        c["source"] in sources for n in value["nodes"] for c in n["observations"]
    )
    assert all(r["sha256"] and len(r["sha256"]) == 64 for r in value["sources"])


def test_portal_forms_scope_dedup_and_unknown_authentication(setup):
    root = b"""<a href="/help?q=private-one">Help</a>
    <a href="/help?q=private-two">Help</a><script src="/app.js"></script>
    <form method="post" action="/session">
    <input name="email" type="email" value="private-email">
    <input name="password" type="password"></form>
    <a href="https://outside.invalid/admin">external reference</a>"""
    responses = [
        ("/", "text/html", root, (("Server", "nginx/1.26.2"),), 200),
        ("/help?q=private-three", "text/html", b"Help", (), 200),
    ]
    runtime, mid, worker = collect_responses(setup, responses)
    with (
        patch("socket.socket", side_effect=AssertionError("Mapping opened a socket")),
        patch(
            "subprocess.Popen", side_effect=AssertionError("Mapping launched a tool")
        ),
    ):
        value = map_application(runtime.database, mid)
    assert_integrity(value)
    assert len(worker.calls) == 2 and value["network_requests_sent"] == 0
    assert node(value, "resource", "http://target/help")["state"] == "observed"
    assert node(value, "resource", "http://target/app.js")["state"] == "inferred"
    outside = node(value, "resource", "https://outside.invalid/admin")
    assert outside["state"] == "inferred"
    assert any(o["value"] == "out_of_scope" for o in outside["observations"])
    form = node(value, "form", ["http://target/", 1])
    assert form["state"] == "observed"
    assert (
        node(value, "http_operation", ["http://target/session", "POST"])["state"]
        == "inferred"
    )
    assert {n["state"] for n in value["nodes"] if n["kind"] == "authentication"} == {
        "observed",
        "unknown",
    }
    assert "private-" not in canonical(value)
    assert application_report(runtime.database, UUID(value["id"])) == value
    view = query_application(runtime.database, UUID(value["id"]), kind="form")
    assert view["nodes"] == [form] and view["relations"] == []


def test_owner_document_is_inferred_and_offline_api_is_observed(setup, tmp_path):
    runtime, mid, _ = collect_responses(
        setup, [("/api/items?limit=private-value", "application/json", b"[]", (), 200)]
    )
    spec = {
        "openapi": "3.0.0",
        "paths": {
            "/api/items": {
                "get": {"parameters": [{"name": "limit", "in": "query"}]},
                "post": {
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "properties": {
                                        "title": {
                                            "type": "string",
                                            "example": "private-example",
                                        }
                                    }
                                }
                            }
                        }
                    }
                },
            },
            "/api/items/{id}": {
                "delete": {"parameters": [{"name": "id", "in": "path"}]}
            },
        },
    }
    path = tmp_path / "owner.json"
    path.write_text(json.dumps(spec))
    doc = import_document(runtime.database, mid, "http://target/openapi.json", path)
    path.unlink()  # Re-reading the normalized archive must not require the input file.
    value = map_application(runtime.database, mid, document_ids=[doc["id"]])
    assert_integrity(value)
    assert (
        node(value, "http_operation", ["http://target/api/items", "GET"])["state"]
        == "observed"
    )
    assert (
        node(value, "http_operation", ["http://target/api/items", "POST"])["state"]
        == "inferred"
    )
    assert (
        node(value, "http_operation", ["http://target/api/items/%7Bid%7D", "DELETE"])[
            "state"
        ]
        == "inferred"
    )
    assert {n["key"][2] for n in value["nodes"] if n["kind"] == "parameter"} == {
        "limit",
        "title",
        "id",
    }
    assert "private-" not in canonical(value)
    assert application_report(runtime.database, UUID(value["id"])) == value
    assert {s["kind"] for s in value["sources"]} == {"http", "owner_document"}
    with ReconStore(runtime.database) as store:
        modified = store.get(UUID(doc["id"]))
        modified["bundle"]["facts"] = []
        store.save(modified)
    with pytest.raises(WebIntegrityError):
        application_report(runtime.database, UUID(value["id"]))


def test_static_spa_contradictory_technologies_do_not_become_confirmed(setup):
    runtime, mid, _ = collect_responses(
        setup,
        [
            (
                "/",
                "text/html",
                b'<div data-reactroot></div><script src="/app.js"></script>',
                (("X-Powered-By", "PHP/8.3.12"),),
                200,
            ),
            (
                "/app.js",
                "application/javascript",
                b"/*! React v19.3.0 */ fetch('/api/catalog'); "
                b"client.post('/api/order');",
                (("X-Powered-By", "PHP/8.2.26"),),
                200,
            ),
        ],
    )
    value = map_application(runtime.database, mid)
    assert_integrity(value)
    php = node(value, "technology", ["http://target", "php"])
    assert php["state"] == "contradictory" and php["confidence"] == 0
    assert any(
        o["attribute"] == "identification_status" and o["value"] == "contradictory"
        for o in php["observations"]
    )
    assert node(value, "technology", ["http://target", "react"])["state"] == "observed"
    assert node(value, "resource", "http://target/api/catalog")["state"] == "inferred"
    assert not any(
        n["kind"] == "http_operation" and "api/catalog" in str(n["key"])
        for n in value["nodes"]
    )


def test_projection_tampering_and_http_proof_changes_are_rejected(setup):
    runtime, mid, _ = collect_responses(
        setup, [("/", "text/html", b'<a href="/help">x</a>', (), 200)]
    )
    value = map_application(runtime.database, mid)
    with ReconStore(runtime.database) as store:
        modified = store.get(UUID(value["id"]))
        modified["nodes"][0]["state"] = "confirmed"
        store.save(modified)
    with pytest.raises(WebIntegrityError):
        application_report(runtime.database, UUID(value["id"]))
    value = map_application(runtime.database, mid)
    with WebStore(runtime.database) as store, store.db:
        store.db.execute("UPDATE web_http_evidence SET payload_sha256=?", ("0" * 64,))
    with pytest.raises(WebIntegrityError):
        application_report(runtime.database, UUID(value["id"]))


def test_historical_archives_unknown_do_not_replay(setup, monkeypatch):
    def old_receipt(*args, **kwargs):
        result = receipt(*args, **kwargs)
        if result.get("response"):
            result["response"].pop("application", None)
        return result

    monkeypatch.setattr("argos.backend.attack.web.runtime.receipt", old_receipt)
    runtime, mid, worker = collect_responses(
        setup,
        [
            (
                "/",
                "text/html",
                b'<form action="/private-form"><input name="missing"></form>',
                (),
                200,
            )
        ],
    )
    value = map_application(runtime.database, mid)
    assert "historical_http_without_application_signals" in value["limitations"]
    assert not any(n["kind"] == "form" for n in value["nodes"])
    assert node(value, "technology", ["http://target", None])["state"] == "unknown"
    assert len(worker.calls) == 1


def test_form_changes_are_retained_as_contradictions(setup):
    runtime, mid, _ = collect_responses(
        setup,
        [
            ("/", "text/html", b'<form method="get" action="/search"></form>', (), 200),
            (
                "/",
                "text/html",
                b'<form method="post" action="/session"></form>',
                (),
                200,
            ),
        ],
    )
    value = map_application(runtime.database, mid)
    form = node(value, "form", ["http://target/", 1])
    assert form["state"] == "contradictory"
    assert form["conflicting_attributes"] == ["action", "method"]


def test_deterministic_graph_budgets_duplicate_claims_and_no_dangling(monkeypatch):
    graph = ApplicationGraph()
    a = graph.node("host", "target", "receipt")
    graph.node("host", "target", "receipt")
    assert len(graph.render()["nodes"]) == 1
    with pytest.raises(ValueError, match="Dangling"):
        graph.edge("exposes", a, "missing", "receipt")
    monkeypatch.setattr("argos.backend.attack.recon.application_graph.MAX_NODES", 1)
    with pytest.raises(ValueError, match="budget"):
        graph.node("host", "another", "receipt")


def test_owner_document_scope_limits_and_mission_binding(setup, tmp_path):
    runtime, mid, _ = collect_responses(setup, [])
    path = tmp_path / "spec.json"
    path.write_text('{"openapi":"3.0.0","paths":{}}')
    with pytest.raises(ValueError, match="scope"):
        import_document(runtime.database, mid, "https://outside.invalid/", path)
    path.write_text("x" * 262145)
    with pytest.raises(ValueError, match="budget"):
        import_document(runtime.database, mid, "http://target/", path)
    with pytest.raises(ValueError, match="budget"):
        map_application(runtime.database, mid, document_ids=["same", "same"])


@pytest.mark.parametrize(
    "case",
    CONSUMERS["mapping"],
    ids=lambda case: case["id"],
)
def test_network_service_relationships_use_verified_pinned_bindings(setup, case):
    from dataclasses import asdict, replace
    from uuid import uuid4

    from argos.backend.attack.pentest.execution_manager import JobState
    from argos.backend.attack.pentest.job_store import JobStore
    from argos.backend.attack.pentest.models import PortObservation, ScanObservation
    from argos.backend.attack.pentest.planner import ScanPlanner

    from test_job_store import request, running, terminal

    responses = []
    binding = case["http_binding"]
    if binding != "absent":
        responses.append(
            ("/", "text/html", b"page", (("Server", "nginx/1.26.2"),), 200)
        )
    runtime, mid, _ = collect_responses(setup, responses)
    address = "127.0.0.1" if binding == "pinned_same_endpoint" else TARGET
    pending = replace(request(), target_ip=address)
    active = running(pending)
    state = JobState(case["stage"])
    done, proof = terminal(active, state)
    observed = None
    if state == JobState.COMPLETED:
        port = PortObservation(address, 80, "tcp", case["port_state"])
        if port.state == "open":
            port = replace(
                port,
                service="http",
                version="1.26.2",
                product="nginx",
                service_method="probed",
                service_confidence=10,
            )
        observed = ScanObservation(address, (port,))
        proof = replace(proof, observation=observed)
    else:
        proof = replace(proof, stdout_xml=pinned_xml(CONSUMERS["partial"]))
    plan = ScanPlanner().initial()
    with JobStore(runtime.database) as store:
        store.create(pending, plan)
        store.advance(active)
        store.advance(done, evidence=proof)
    stage = dict(
        target=address,
        requested_ports=list(plan.ports),
        job_id=str(pending.id),
        state=state.value,
    )
    if observed is not None:
        stage["observation"] = asdict(observed)
    run_id = uuid4()
    run: dict = dict(
        id=str(run_id),
        kind="network",
        mission_id=str(pending.mission_id),
        status="completed",
        reason="fixture",
        stages=[stage],
    )
    with ReconStore(runtime.database) as store:
        store.initialize()
        store.save(run)
    value = map_application(runtime.database, mid, run_id)
    assert_integrity(value)
    assert (
        any(e["relation"] == "exposes" for e in value["relations"])
        is case["base_exposes"]
    )
    by_source = {r["source_id"]: r for r in value["sources"]}
    endpoint_sources = [
        by_source[source]["kind"]
        for edge in value["relations"]
        if edge["relation"] == "network_endpoint"
        for source in edge["evidence"]
    ]
    assert sorted(endpoint_sources) == case["base_endpoint_sources"]
    if observed is not None:
        assert node(value, "service", f"tcp://{address}:80")["state"] == "observed"
    if case["base_technology_state"] is not None:
        assert (
            node(value, "technology", ["http://target", "nginx"])["state"]
            == case["base_technology_state"]
        )
    assert application_report(runtime.database, UUID(value["id"])) == value
    network_only = map_application(runtime.database, network_run_id=run_id)
    assert not any(n["kind"] == "application" for n in network_only["nodes"])


def test_saved_selection_does_not_change_when_new_receipts_arrive(setup, monkeypatch):
    import importlib

    module = importlib.import_module("argos.backend.attack.recon.fingerprint")
    monkeypatch.setattr(module, "MAX_HTTP", 1)
    runtime, mid, worker, _, _ = setup()
    with runtime:
        for path in ("/", "/later"):
            worker.response = HTTPExchange(
                "completed", None, 200, (("Content-Type", "text/html"),), b"page", True
            )
            rid = runtime.submit(WebRequest(mid, "http://target" + path))
            runtime.run(rid)
            if path == "/":
                initial = map_application(runtime.database, mid)
    assert not initial["http_selection_limited"]
    assert application_report(runtime.database, UUID(initial["id"])) == initial
    current = map_application(runtime.database, mid)
    assert current["http_selection_limited"]
    assert "http_observation_limit" in current["limitations"]
    assert application_report(runtime.database, UUID(current["id"])) == current


def test_context_view_links_uncertain_receipt_without_rewriting_graph(setup):
    from argos.backend.attack.recon.mapping_context import application_context_report

    r, mid, _ = collect_responses(setup, [("/shell", "text/html", b"<main/>", (), 200)])
    value = map_application(r.database, mid)
    source = next(s for s in value["sources"] if s["kind"] == "http")
    entry = {
        "candidate_id": "selected",
        "state": "examined",
        "outcome": "generic_response_suspected",
        "http_status": 200,
        "evidence": [{"id": source["id"], "sha256": source["sha256"]}],
    }
    ctx = {
        "id": source["id"],
        "mission_id": str(mid),
        "status": "partial",
        "reason": "coverage_partial",
        "ledger": [
            entry,
            {
                "candidate_id": "skipped",
                "state": "not_examined",
                "outcome": "unknown",
                "evidence": [],
            },
        ],
    }
    candidate = dict(
        id="selected",
        method="GET",
        url="http://target/shell",
        decision="selected",
        basis="map_reference",
        evidence=[source["source_id"]],
        map_nodes=[],
    )
    plan = dict(
        id="plan",
        map_run_id=value["id"],
        selection={
            "candidates": [
                candidate,
                dict(candidate, id="skipped", decision="candidate_budget"),
            ]
        },
    )
    before = r.database.read_bytes()
    with patch(
        "argos.backend.attack.recon.mapping_context.context_report_with_plan",
        return_value=(ctx, plan),
    ):
        view = application_context_report(
            r.database, UUID(value["id"]), UUID(ctx["id"])
        )
        responses = view.pop("http_response_observations")
        assert len(responses) == 1
        expected = json.loads(REFERENCE.read_text())["synthetic"]["shell"][0]
        assert all(
            responses[0][key] == expected[key]
            for key in ("method", "http_status", "classification")
        )
        projected = view.pop("contextual_observations")
        assert view == value
        assert projected["status"] == "partial"
        assert projected["ledger"][0] == dict(
            entry,
            map_links=[
                dict(
                    node_id=node(value, "resource", "http://target/shell")["id"],
                    source_id=source["source_id"],
                    request_id=source["id"],
                )
            ],
        )
        assert projected["ledger"][1]["map_links"] == []
        assert projected["ledger"][1]["outcome"] == "unknown"
        trace, skipped = projected["candidate_traces"]
        assert trace["reference_source_ids"] == [source["source_id"]]
        assert skipped["decision"] == "candidate_budget" and skipped["requests"] == []
        req = trace["requests"][0]
        assert req["request_id"] == source["id"]
        assert req["receipt_sha256"] == source["sha256"]
        assert req["map_operation_id"] == responses[0]["operation_id"]
        with WebStore(r.database, readonly=True) as store:
            ticket = store.ticket(UUID(source["id"]))
        assert ticket is not None
        assert req["reservation_sha256"] == ticket["reservation_sha256"]
        entry["evidence"][0]["sha256"] = "0" * 64
        with pytest.raises(WebIntegrityError, match="differs from verified candidate"):
            application_context_report(r.database, UUID(value["id"]), UUID(ctx["id"]))
        ctx["mission_id"] = "other"
        with pytest.raises(ValueError, match="same mission"):
            application_context_report(r.database, UUID(value["id"]), UUID(ctx["id"]))
    assert r.database.read_bytes() == before


def test_map_response_semantics_follow_each_receipt_on_one_operation(setup):
    from argos.backend.attack.recon.mapping_context import application_map_report

    runtime, mid, worker = collect_responses(
        setup,
        [
            ("/schedule?rev=private-one", "text/plain", b"unknown", (), 404),
            ("/schedule?rev=private-two", "text/plain", b"gone", (), 410),
            ("/schedule?rev=private-three", "text/plain", b"published", (), 200),
        ],
    )
    graph = map_application(runtime.database, mid)
    before = runtime.database.read_bytes()
    view = application_map_report(runtime.database, UUID(graph["id"]))
    observations = view.pop("http_response_observations")
    assert view == graph and runtime.database.read_bytes() == before
    assert len(worker.calls) == len(observations) == 3
    assert {item["node_id"] for item in observations} == {
        node(graph, "resource", "http://target/schedule")["id"]
    }
    assert {item["operation_id"] for item in observations} == {
        node(graph, "http_operation", ["http://target/schedule", "GET"])["id"]
    }
    expected = json.loads(REFERENCE.read_text())["synthetic"]["schedule"]
    fields = ("method", "http_status", "classification")
    assert {tuple(item[key] for key in fields) for item in observations} == {
        tuple(item[key] for key in fields) for item in expected
    }
    assert len({item["request_id"] for item in observations}) == 3
    assert "private-" not in canonical(observations)
