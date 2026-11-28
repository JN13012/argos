"""Score frozen local evidence and fixed in-memory fixtures without network I/O."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from argos.backend.attack.web.discovery import inspect_response
from argos.backend.attack.web.transport import HTTPExchange
from benchmarks.recon_v2.audit import CATALOG, path_of, read_json, sha256
from benchmarks.recon_v2.qualify_baseline import APPS, PIN, historical

ORIGIN = "https://fixture.invalid"
# Independent expectations for the static projection of the published fixture
# contracts, keyed by source, target and provenance. Each source is fed once.
EXPECTED_EDGES = {
    "portal": {("/", "/guide/", "html"), ("/guide/", "/guide/intro", "html")},
    "spa": {("/", "/app.js", "html"), ("/app.js", "/api/cards", "javascript")},
    "api": {("/", "/openapi.json", "html"), ("/openapi.json", "/v1/books", "openapi")},
}


def score[Item](actual: set[Item], expected: set[Item]) -> dict:
    hits = len(actual & expected)
    return {
        "matched": hits,
        "expected": len(expected),
        "emitted": len(actual),
        "recall": hits / len(expected) if expected else None,
        "precision": hits / len(actual) if actual else None,
        "omissions": sorted(expected - actual, key=str),
        "unexpected": sorted(actual - expected, key=str),
    }


def fixture_response(name: str, path: str, method: str) -> HTTPExchange:
    metadata: list[tuple[str, str]] = []
    chunks: list[bytes] = []

    def start_response(status, headers, _exc_info=None, /):
        metadata.extend([("status", status), *headers])
        return chunks.append

    chunks.extend(
        APPS[name]({"REQUEST_METHOD": method, "PATH_INFO": path}, start_response)
    )
    status = int(metadata[0][1].split()[0])
    return HTTPExchange(
        "completed", None, status, tuple(metadata[1:]), b"".join(chunks), True
    )


def fixture_sample(name: str, rows: list[dict]) -> dict:
    observed: dict[str, dict] = {}
    edges = set()
    for row in rows:
        path = row["path"]
        exchange = fixture_response(name, path, row["method"])
        start, cpu_start = perf_counter(), process_time()
        capture = inspect_response(ORIGIN + path, exchange)
        elapsed, cpu = perf_counter() - start, process_time() - cpu_start
        if row["visibility"] != "negative":
            for ref in capture["references"]:
                if ref["verify"]:
                    target = ref["url"]
                    if target.startswith(ORIGIN + "/"):
                        target = path_of(target)
                    edges.add((path, target, ref["provenance"]))
        observed[path] = {
            "status": exchange.status,
            "seconds": elapsed,
            "cpu_seconds": cpu,
            "classification": capture["reason"],
            "analysis": capture["analysis"],
            "parser_limited": capture["public"]["parser_limited"],
            "content_fingerprint": capture["content_fingerprint"],
        }
    generic = name == "spa" and (
        observed["/"]["content_fingerprint"] is not None
        and observed["/"]["content_fingerprint"]
        == observed["/absent"]["content_fingerprint"]
    )
    return {
        "edges": score(edges, EXPECTED_EDGES[name]),
        "edges_by_provenance": {
            provenance: score(
                {edge for edge in edges if edge[2] == provenance},
                {edge for edge in EXPECTED_EDGES[name] if edge[2] == provenance},
            )
            for provenance in ("html", "javascript", "openapi")
        },
        "generic_shell_control": generic,
        "sources": observed,
    }


def archive_sample(root: Path, catalog: dict, replay: dict) -> dict:
    result = {}
    for lab, bundle in replay["trials"].items():
        contract = catalog[lab]
        result[lab] = {}
        for version, suffix in (("m27", "r3"), ("m271", "r1")):
            trial = read_json(
                root / version / f"{lab}-contextual-{suffix}" / "trial.json"
            )
            reference = read_json(root / version / f"{lab}-reference.json")
            metrics = bundle[version]
            origin = trial["url"].rstrip("/")
            replies = {
                (row["method"], path_of(row["url"]))
                for row in trial["transactions"]
                if row["url"].startswith(origin + "/") and row["status"] is not None
            }
            expected = {(r["method"], r["path"]) for r in contract["resources"]}
            controls = {("GET", path) for path in contract["absent_controls"]}
            statuses = Counter(
                row["status"]
                for row in trial["transactions"]
                if row["url"].startswith(origin + "/")
                and (row["method"], path_of(row["url"])) in controls
                and row["status"] is not None
            )
            tech = {
                item["technology"]: item
                for item in metrics["fingerprinting"]
                if item["technology"] and item["status"] in {"probable", "confirmed"}
            }
            result[lab][version] = {
                "http": {
                    "reference_answered": len(replies & expected),
                    "sample_size": len(expected),
                    "sample_recall": len(replies & expected) / len(expected),
                    "omissions": sorted(expected - replies),
                    "configured_answered": sum(
                        r["exposure"] == "configured"
                        and (r["method"], r["path"]) in replies
                        for r in contract["resources"]
                    ),
                    "configured_sample_size": sum(
                        r["exposure"] == "configured" for r in contract["resources"]
                    ),
                    "negative_controls_total": len(controls),
                    "negative_controls_answered": len(replies & controls),
                    "negative_reply_statuses": statuses,
                    "outside_reference_and_controls": len(
                        replies - expected - controls
                    ),
                    "presence_precision": None,
                    "ambiguous_receipts": len(metrics["generic"]),
                },
                "technologies": score(set(tech), set(reference["technologies"])),
                "technology_observations": {
                    name: {
                        "status": item["status"],
                        "version": item["version"],
                        "version_status": item["version_status"],
                        "reference_versions": reference["versions"].get(name),
                    }
                    for name, item in tech.items()
                },
            }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    args = parser.parse_args()
    if sha256(CATALOG) != PIN:
        raise ValueError("M4.2b reference differs from frozen corpus")
    corpus = read_json(CATALOG)
    replay = historical(args.archives)
    result = {
        "schema": 1,
        "python": sys.version,
        "catalog_sha256": PIN,
        "archive_scores": archive_sample(args.archives, corpus["historical"], replay),
        "archive_replay": replay,
        "fixture_capture": {
            name: [fixture_sample(name, rows) for _ in range(3)]
            for name, rows in corpus["fixtures"].items()
        },
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
