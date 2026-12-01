"""Measure read-only reconstruction of one receipt on synthetic SQLite copies."""

import hashlib
import json
import math
import platform
import statistics
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

from argos.backend.attack.pentest.evidence_store import ScanEvidence
from argos.backend.attack.pentest.execution_manager import JobSnapshot, JobState
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.nmap_consultation import public_archive_summary
from argos.backend.attack.pentest.nmap_extended import project_archive, projection_bytes
from argos.backend.attack.pentest.nmap_parser import parse_nmap_xml
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.observability.journal import ArchiveGrant, open_archive

_SAMPLES = 30
_FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "tests/fixtures/nmap_qualification/complete.xml"
)


def _measure(root: Path, label: str, xml: bytes, ports: tuple[int, ...]) -> dict:
    addr = "192.0.2.15"
    mission, job = UUID(int=1), UUID(int=2)
    now = datetime(2024, 1, 1, tzinfo=UTC)
    started, finished = now + timedelta(seconds=1), now + timedelta(seconds=2)
    path = root / f"{label}.sqlite"
    plan = ScanPlan("synthetic", ports, False, "Synthetic fixture")
    with JobStore(path) as store:
        store.create(
            JobSnapshot(job, mission, addr, JobState.PENDING, now, None, None, None),
            plan,
        )
        store.advance(
            JobSnapshot(job, mission, addr, JobState.RUNNING, now, started, None, None)
        )
        store.advance(
            JobSnapshot(
                job, mission, addr, JobState.COMPLETED, now, started, finished, None
            ),
            evidence=ScanEvidence(
                job,
                mission,
                addr,
                plan.phase,
                "completed",
                ("synthetic", addr),
                started,
                finished,
                0,
                xml,
                b"",
                parse_nmap_xml(xml, addr, ports),
            ),
        )
        _, proof = store.read_verified(job)
    assert proof is not None
    original = path.read_bytes()
    path.chmod(0o600)
    grant = ArchiveGrant(root, Path(path.name), UUID(int=3), frozenset({mission}))
    views = ("verify", "full", "summary")
    elapsed: dict[str, list[float]] = {view: [] for view in views}
    sizes: dict[str, int] = {}
    digests: dict[str, str] = {}
    for index in range(_SAMPLES):
        offset = index % len(views)
        order = views[offset:] + views[:offset]
        for view in order:
            start = time.monotonic_ns()
            if view == "verify":
                with (
                    open_archive(grant, mission) as db,
                    JobStore(":memory:", archive=db) as store,
                ):
                    row = db.execute(
                        "SELECT 1 FROM pentest_jobs WHERE id=? AND mission_id=?",
                        (str(job), str(mission)),
                    ).fetchone()
                    assert row is not None
                    _, verified = store.read_verified(job)
                    assert verified is not None and verified.receipt == proof.receipt
                    out = verified.receipt.record_sha256.encode()
            else:
                data = project_archive(
                    grant, mission, job, expected_receipt=proof.receipt.record_sha256
                )
                assert data["observations"]["availability"] == "available"
                out = projection_bytes(
                    public_archive_summary(data) if view == "summary" else data
                )
            elapsed[view].append((time.monotonic_ns() - start) / 1e6)
            sizes[view] = len(out)
            digest = hashlib.sha256(out).hexdigest()
            assert digests.setdefault(view, digest) == digest
    assert path.read_bytes() == original
    return {
        "xml_bytes": len(xml),
        "xml_sha256": hashlib.sha256(xml).hexdigest(),
        **{
            view: {
                "bytes": sizes[view],
                "median_ms": round(statistics.median(samples), 3),
                "p95_ms": round(sorted(samples)[math.ceil(0.95 * _SAMPLES) - 1], 3),
                "sha256": digests[view],
            }
            for view, samples in elapsed.items()
        },
    }


def main() -> None:
    xml = _FIXTURE.read_bytes()
    ports = tuple(range(1, 33))
    rows = b"".join(
        f'<port protocol="tcp" portid="{port}"><state state="open"/></port>'.encode()
        for port in ports
    )
    dense = (
        b'<nmaprun><host><address addr="192.0.2.15" addrtype="ipv4"/><ports>'
        + rows
        + b'</ports></host><runstats><finished exit="success"/></runstats></nmaprun>'
    )
    near_limit = dense.replace(b"<host>", b"<padding/>" * 49_900 + b"<host>", 1)
    with tempfile.TemporaryDirectory(prefix="argos-nmap-archive-") as directory:
        root = Path(directory).resolve()
        result = {
            "python": platform.python_version(),
            "system": platform.platform(),
            "samples_per_view": _SAMPLES,
            "fixture": _measure(root, "fixture", xml, (22, 80, 443)),
            "32_ports": _measure(root, "bounded", dense, ports),
            "element_limit": _measure(root, "limit", near_limit, ports),
        }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
