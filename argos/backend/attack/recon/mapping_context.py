"""Read-only response and provenance views over verified application maps."""

from uuid import UUID

from argos.backend.attack.web.receipts import WebIntegrityError
from argos.backend.attack.web.store import WebStore

from .application_mapping import application_report
from .context_execution import context_report_with_plan


def _response_observations(graph: dict) -> dict[str, dict]:
    sources = {s["source_id"]: s for s in graph["sources"] if s["kind"] == "http"}
    resources = {n["key"]: n for n in graph["nodes"] if n["kind"] == "resource"}
    observations = {}
    for operation in graph["nodes"]:
        if operation["kind"] != "http_operation":
            continue
        url, method = operation["key"]
        for item in operation["observations"]:
            source = sources.get(item["source"])
            if item["attribute"] != "response_status" or source is None:
                continue
            status = item["value"]
            observations[source["id"]] = dict(
                node_id=resources[url]["id"],
                operation_id=operation["id"],
                source_id=source["source_id"],
                request_id=source["id"],
                receipt_sha256=source["sha256"],
                method=method,
                http_status=status,
                classification="not_found"
                if status in {404, 410}
                else "response_received",
            )
    return observations


def application_map_report(database, map_id: UUID) -> dict:
    graph = application_report(database, map_id)
    return dict(
        graph, http_response_observations=list(_response_observations(graph).values())
    )


def application_context_report(database, map_id: UUID, context_id: UUID) -> dict:
    graph = application_report(database, map_id)
    context, plan = context_report_with_plan(database, context_id)
    if context["mission_id"] != graph["mission_id"]:
        raise ValueError("Context and map must belong to the same mission")
    if context["status"] == "running":
        raise ValueError("Context run must be terminal")
    observations = _response_observations(graph)
    candidates = {c["id"]: c for c in plan["selection"]["candidates"]}
    ledger = []
    traces = []
    with WebStore(database, readonly=True) as store:
        for entry in context["ledger"]:
            candidate = candidates[entry["candidate_id"]]
            links = []
            requests = []
            for ref in entry["evidence"]:
                request_id = UUID(ref["id"])
                request, row = store.private_request(request_id)
                if (
                    str(request.mission_id) != context["mission_id"]
                    or request.url != candidate["url"]
                    or request.method != candidate["method"]
                    or row["evidence_sha256"] != ref["sha256"]
                ):
                    raise WebIntegrityError(
                        "Context request or receipt differs from verified candidate"
                    )
                ticket = store.ticket(request_id)
                mapped = observations.get(ref["id"])
                if mapped is not None:
                    if mapped["receipt_sha256"] != ref["sha256"]:
                        raise WebIntegrityError(
                            "Context receipt differs from map source"
                        )
                    links.append(
                        {
                            key: mapped[key]
                            for key in ("node_id", "source_id", "request_id")
                        }
                    )
                requests.append(
                    dict(
                        request_id=ref["id"],
                        state=row["state"],
                        reservation_sha256=ticket["reservation_sha256"]
                        if ticket
                        else None,
                        receipt_sha256=ref["sha256"],
                        map_node_id=mapped["node_id"] if mapped else None,
                        map_operation_id=mapped["operation_id"] if mapped else None,
                        map_state="linked" if mapped else "not_in_map_snapshot",
                    )
                )
            # The ledger classifies its last current receipt. Earlier responses
            # for the same candidate keep their own classifications.
            if entry["outcome"] == "generic_response_suspected" and entry["evidence"]:
                mapped = observations.get(entry["evidence"][-1]["id"])
                if mapped is not None:
                    if mapped["http_status"] != entry["http_status"]:
                        raise WebIntegrityError(
                            "Context HTTP status differs from map source"
                        )
                    mapped["classification"] = entry["outcome"]
            ledger.append(dict(entry, map_links=links))
            traces.append(
                dict(
                    candidate_id=candidate["id"],
                    method=candidate["method"],
                    decision=candidate["decision"],
                    basis=candidate["basis"],
                    reference_source_ids=candidate["evidence"],
                    reference_node_ids=candidate["map_nodes"],
                    requests=requests,
                )
            )
    return dict(
        graph,
        http_response_observations=list(observations.values()),
        contextual_observations=dict(
            schema_version=1,
            run_id=context["id"],
            status=context["status"],
            reason=context["reason"],
            ledger=ledger,
            plan_id=plan["id"],
            reference_map_id=plan["map_run_id"],
            candidate_traces=traces,
        ),
    )
