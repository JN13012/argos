"""Compare read-only observability with the owning archive readers."""

import argparse
import json
import resource
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter, process_time
from uuid import NAMESPACE_URL, UUID, uuid5

from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.web.observability import WEB
from argos.backend.attack.web.receipts import digest
from argos.backend.attack.web.store import WebStore
from argos.backend.core.decision_audit import DecisionAudit
from argos.backend.core.observability.contracts import Availability
from argos.backend.core.observability.journal import (
    ArchiveGrant,
    open_archive,
    read_page,
)
from argos.backend.core.observability.reporting import page_view

from .audit import CATALOG, LABS, read_json, verify_archive
from .audit import sha256 as file_sha256

STREAMS = (PENTEST, WEB)


def historical(grant, mission):
    """Select the same transition and proof fields directly from source readers."""
    events, proofs = {}, set()
    with open_archive(grant, mission) as db:
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_schema")}
        if "pentest_decisions" in tables:
            with DecisionAudit(":memory:", archive=db) as audit:
                for entry in audit.list_for_mission(mission):
                    events[("pentest.policy_decision", str(entry.id), 0)] = (
                        "allowed" if entry.allowed else "denied"
                    )
        if "pentest_jobs" in tables:
            with JobStore(":memory:", archive=db) as jobs:
                for (rid,) in db.execute(
                    "SELECT id FROM pentest_jobs WHERE mission_id=?", (str(mission),)
                ):
                    _, proof = jobs.read_verified(UUID(rid))
                    for e in jobs.events_for_job(UUID(rid)):
                        events[("pentest.job_event", str(e.sequence), e.sequence)] = (
                            e.state
                        )
                    if proof:
                        proofs.add(
                            ("pentest.scan_receipt", rid, proof.receipt.record_sha256)
                        )
        if "web_http_denials" in tables:
            for (seq,) in db.execute(
                "SELECT sequence FROM web_http_denials WHERE mission_id=?",
                (str(mission),),
            ):
                events[("web.refusal", str(seq), seq)] = "denied"
        if "web_http_requests" in tables:
            with WebStore(":memory:", archive=db) as store:
                for (rid,) in db.execute(
                    "SELECT id FROM web_http_requests WHERE mission_id=?",
                    (str(mission),),
                ):
                    request, row = store.private_request(UUID(rid))
                    for i, e in enumerate(store.events(request.request_id), 1):
                        events[("web.request_event", rid, i)] = e["state"]
                        proofs.add(("web.request_event", rid, digest(e)))
                    proofs.add(("web.request", rid, row["request_sha256"]))
                    if store.evidence(request.request_id):
                        proofs.add(("web.receipt", rid, row["evidence_sha256"]))
                    if ticket := store.ticket(request.request_id):
                        proofs.add(("web.ticket", rid, ticket["reservation_sha256"]))
    return events, proofs, None


def federated(grant, mission):
    events, proofs = {}, set()
    size = 0
    after = None
    while True:
        page = read_page(grant, mission, STREAMS, limit=256, after=after)
        for e in page.events:
            key = (e.source.kind, str(e.source.key), e.sequence or 0)
            if key in events:
                raise ValueError("Duplicate federated source event")
            events[key] = e.state
            refs = [e.source, *(ref for _, ref in e.references)]
            proofs.update(
                (ref.kind, str(ref.key), ref.sha256)
                for ref in refs
                if ref.status is Availability.VERIFIED
            )
        size += len(json.dumps(page_view(page), separators=(",", ":")).encode())
        after = page.next_cursor
        if after is None:
            return events, proofs, size


def run(root: Path, mode: str) -> dict:
    manifests = read_json(CATALOG)["archives"]
    files = {name: verify_archive(root / name, pin) for name, pin in manifests.items()}
    work = []
    for version, suffix in (("m27", "r3"), ("m271", "r1")):
        for name in LABS:
            label = f"{version}/{name}-contextual-{suffix}"
            directory = root / label
            trial = read_json(directory / "trial.json")
            ids = frozenset(
                UUID(trial[k]) for k in ("mission_id", "network_mission_id")
            )
            grant = ArchiveGrant(
                directory,
                Path("missions.sqlite"),
                uuid5(NAMESPACE_URL, "argos/qualification/" + label),
                ids,
            )
            work.extend((label, grant, uid) for uid in sorted(ids))
    times = []
    cpu = []
    reader = historical if mode == "baseline" else federated
    for _ in range(3):
        start, cpu_start = perf_counter(), process_time()
        counts: Counter[str] = Counter()
        signatures = []
        for _, grant, mission in work:
            observed, proofs, size = reader(grant, mission)
            payload = json.dumps(
                [sorted(observed.items()), sorted(proofs)], separators=(",", ":")
            )
            signatures.append(sha256(payload.encode()).hexdigest())
            counts.update(
                events=len(observed),
                verified_refs=len(proofs),
                normalized_bytes=len(payload.encode()),
                export_bytes=size or 0,
            )
            counts.update(Counter(k[0] for k in observed))
        times.append(perf_counter() - start)
        cpu.append(process_time() - cpu_start)
    for label, grant, _ in work:
        file = grant.root / grant.relative_database
        source = file.relative_to(root).as_posix().split("/", 1)[1]
        if file_sha256(file) != files[label.split("/", 1)[0]][source]:
            raise ValueError("Archive changed during qualification")
    return {
        "mode": mode,
        "archives": {name: len(entries) for name, entries in files.items()},
        "missions": len(work),
        "counts": counts,
        "signatures": signatures,
        "wall_seconds": times,
        "cpu_seconds": cpu,
        "wall_median": median(times),
        "cpu_median": median(cpu),
        "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "persistent_growth_bytes": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--mode", choices=("baseline", "federated"), required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.archives.resolve(), args.mode), indent=2))


if __name__ == "__main__":
    main()
