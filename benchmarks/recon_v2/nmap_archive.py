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
from argos.backend.attack.pentest.models import ScanObservation
from argos.backend.attack.pentest.nmap_consultation import public_archive_summary
from argos.backend.attack.pentest.nmap_extended import project_archive, projection_bytes
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.observability.journal import ArchiveGrant, open_archive

_SAMPLES = 30
_FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "tests/fixtures/nmap_qualification/complete.xml"
)


def prepare_archive(
    root: Path,
    label: str,
    xml: bytes,
    ports: tuple[int, ...],
    observation: ScanObservation | None,
) -> tuple[Path, ArchiveGrant, UUID, UUID, str]:
    """Create a stable synthetic receipt using an independently supplied observation."""
    addr = "192.0.2.15"
    mission, job = UUID(int=1), UUID(int=2)
    now = datetime(2024, 1, 1, tzinfo=UTC)
    started, finished = now + timedelta(seconds=1), now + timedelta(seconds=2)
    path = root / f"{label}.sqlite"
    plan = ScanPlan("synthetic", ports, False, "Synthetic fixture")
    state = JobState.TIMED_OUT if observation is None else JobState.COMPLETED
    with JobStore(path) as store:
        store.create(
            JobSnapshot(job, mission, addr, JobState.PENDING, now, None, None, None),
            plan,
        )
        store.advance(
            JobSnapshot(job, mission, addr, JobState.RUNNING, now, started, None, None)
        )
        store.advance(
            JobSnapshot(job, mission, addr, state, now, started, finished, None),
            evidence=ScanEvidence(
                job,
                mission,
                addr,
                plan.phase,
                state.value,
                ("synthetic", addr),
                started,
                finished,
                0,
                xml,
                b"",
                observation,
            ),
        )
        _, proof = store.read_verified(job)
    assert proof is not None
    path.chmod(0o600)
    grant = ArchiveGrant(root, Path(path.name), UUID(int=3), frozenset({mission}))
    return path, grant, mission, job, proof.receipt.record_sha256


def verify_receipt(
    grant: ArchiveGrant, mission: UUID, job: UUID, expected: str
) -> bytes:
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
        assert verified is not None and verified.receipt.record_sha256 == expected
        return verified.receipt.record_sha256.encode()


def _measure(root: Path, label: str, xml: bytes, ports: tuple[int, ...]) -> dict:
    from argos.backend.attack.pentest.nmap_model import ReadPlan
    from argos.backend.attack.pentest.nmap_projection import project_legacy
    from argos.backend.attack.pentest.nmap_reader import read_nmap

    target = "192.0.2.15"
    observation, _, _ = project_legacy(read_nmap(xml, ReadPlan(target, target, ports)))
    path, grant, mission, job, receipt = prepare_archive(
        root, label, xml, ports, observation
    )
    original = path.read_bytes()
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
                out = verify_receipt(grant, mission, job, receipt)
            else:
                data = project_archive(grant, mission, job, expected_receipt=receipt)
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


def archive_inputs() -> dict[str, tuple[bytes, tuple[int, ...]]]:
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
    return {
        "fixture": (_FIXTURE.read_bytes(), (22, 80, 443)),
        "32_ports": (dense, ports),
        "element_limit": (near_limit, ports),
    }


def nse_workload(script_count: int = 128) -> tuple[bytes, tuple[int, ...]]:
    xml, ports = archive_inputs()["32_ports"]
    elem = b'<elem key="duplicate">' + b"x" * 448 + b"</elem>"
    script = (
        b'<script id="fixture-annotation" output="PRIVATE_NSE_FIXTURE">'
        + elem * 8
        + b"</script>"
    )
    return (
        xml.replace(
            b"</host>",
            b"<hostscript>" + script * script_count + b"</hostscript></host>",
        ),
        ports,
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="argos-nmap-archive-") as directory:
        root = Path(directory).resolve()
        result = {
            "python": platform.python_version(),
            "system": platform.platform(),
            "samples_per_view": _SAMPLES,
            **{
                label: _measure(root, label, xml, ports)
                for label, (xml, ports) in archive_inputs().items()
            },
        }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
