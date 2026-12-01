"""Consult synthetic receipts through the real CLI and read-only Results API."""

import json
import sqlite3
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from argos.backend.api.main import create_app
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.config import ResultArchiveAccess, ResultSource
from argos.backend.core.lifecycle.inventory import inspect
from argos.backend.core.mission_store import MissionRecord, MissionStore
from argos.backend.core.missions import Mission
from argos.backend.core.observability.journal import ArchiveGrant, read_page
from argos.backend.core.policy import Action
from argos.backend.core.scope import TargetScope
from argos.backend.lifecycle import read_inventory
from argos.cli import main
from httpx import ASGITransport, AsyncClient

from test_job_store import request, running, terminal
from test_results_api import IsolatedSettings

FIXTURE = Path(__file__).parent / "fixtures/nmap_qualification/complete.xml"


@pytest.fixture
def receipt_archive(tmp_path):
    path = tmp_path / "jobs.sqlite3"
    now = datetime.now(UTC)
    mission = Mission.draft("Synthetic", "Read only", now + timedelta(hours=1))
    scope = TargetScope(("192.0.2.15/32",))
    with MissionStore(path) as missions:
        missions.create(
            MissionRecord(mission, scope, frozenset({Action.TCP_CONNECT_SCAN}))
        )
    pending = replace(request(), mission_id=mission.id, target_ip="192.0.2.15")
    active = running(pending)
    done, evidence = terminal(active)
    xml = (
        FIXTURE.read_bytes()
        .replace(
            b"<ports>",
            b'<hostnames><hostname name="PRIVATE_NAME.invalid" type="PTR"/></hostnames>'
            b"<ports>",
        )
        .replace(
            b'conf="10"/>',
            b'conf="10"><cpe>cpe:/a:example:PRIVATE_CPE</cpe></service>'
            b'<script id="private-script" output="PRIVATE_NSE"/>',
        )
    )
    plan = ScanPlan(evidence.phase, (22, 80, 443), False, "Synthetic")
    with JobStore(path) as jobs:
        jobs.create(pending, plan)
        jobs.advance(active)
        jobs.advance(done, evidence=replace(evidence, stdout_xml=xml))
        _, proof = jobs.read_verified(pending.id)
    assert proof is not None
    path.chmod(0o600)
    grant = ArchiveGrant(tmp_path, Path(path.name), uuid4(), frozenset({mission.id}))
    return path, grant, mission.id, pending.id, proof.receipt


def test_cli_round_trip_and_lifecycle_parity(receipt_archive, capsys):
    path, grant, mission_id, job_id, receipt = receipt_archive
    before = path.read_bytes()
    page = read_page(grant, mission_id, (PENTEST,))
    inventory = inspect(
        grant.root,
        read_inventory,
        selected=(grant.relative_database,),
        mission=mission_id,
    )
    command = [
        "data",
        "archive-nmap-receipt",
        "--root",
        str(grant.root),
        "--db",
        str(grant.relative_database),
        "--archive-id",
        str(grant.archive_id),
        "--mission-id",
        str(mission_id),
        "--job-id",
        str(job_id),
        "--receipt-sha256",
    ]
    assert main(command + [receipt.record_sha256]) == 0
    projection = json.loads(capsys.readouterr().out)
    assert projection["source"]["receipt_sha256"] == receipt.record_sha256
    assert projection["source"]["xml_sha256"] == receipt.xml_sha256
    [host] = projection["observations"]["value"]
    assert host["names"][0]["name"]["value"] == "PRIVATE_NAME.invalid"
    service = host["ports"]["explicit"][0]["service"]["value"]
    assert service["cpes"][0]["value"] == "cpe:/a:example:PRIVATE_CPE"
    assert "PRIVATE_NSE" not in json.dumps(projection)
    [first, second] = host["ports"]["attributed"]
    assert [row["port"]["number"] for row in (first, second)] == [22, 80]
    assert first["state"]["provenance"]["kind"] == "aggregate_inferred"
    assert any(
        ref.sha256 == receipt.record_sha256
        for event in page.events
        for _, ref in event.references
    )
    assert any(
        entry.content_sha256 == receipt.record_sha256 for entry in inventory.entries
    )
    assert page == read_page(grant, mission_id, (PENTEST,))
    assert inventory == inspect(
        grant.root,
        read_inventory,
        selected=(grant.relative_database,),
        mission=mission_id,
    )
    assert main(command + ["0" * 64]) == 1
    assert capsys.readouterr().out == ""
    command[command.index("--mission-id") + 1] = str(uuid4())
    assert main(command + [receipt.record_sha256]) == 1
    assert capsys.readouterr().out == ""
    assert path.read_bytes() == before
    assert not list(path.parent.glob("jobs.sqlite3-*"))


@pytest.mark.anyio
async def test_opt_in_api_archive_is_redacted_and_scoped(receipt_archive):
    path, grant, mission_id, job_id, receipt = receipt_archive
    other = uuid4()
    source = ResultSource(
        label="Synthetic",
        database=path,
        nmap_archive=ResultArchiveAccess(
            archive_id=grant.archive_id,
            missions=frozenset({mission_id, other}),
        ),
    )
    app = create_app(
        IsolatedSettings(
            result_sources={
                "allowed": source,
                "disabled": ResultSource(label="Disabled", database=path),
            }
        )
    )
    before = path.read_bytes()
    base = f"/api/v1/results/allowed/missions/{mission_id}"
    url = f"{base}/evidence/nmap/{job_id}/extended"
    parameter = {"receipt_sha256": receipt.record_sha256}
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        mission = await client.get(base)
        assert mission.status_code == 200
        assert mission.json()["evidence"][0]["extended_url"] == (
            f"{url}?receipt_sha256={receipt.record_sha256}"
        )
        result = await client.get(url, params=parameter)
        assert result.status_code == 200
        assert result.headers["cache-control"] == "no-store"
        view = result.json()
        assert view["source"]["receipt_sha256"] == receipt.record_sha256
        assert view["source"]["xml_sha256"] == receipt.xml_sha256
        [host] = view["observations"]["value"]
        assert host["name_count"] == 1
        assert host["ports"][0]["service"]["cpe_count"] == 1
        assert host["ports"][1]["state"]["provenance"]["selector"] == {
            "section": "extraports",
            "index": 0,
        }
        assert "PRIVATE_" not in result.text
        assert "192.0.2.15" not in result.text
        assert str(path) not in result.text
        for wrong in (
            url.replace("/allowed/", "/disabled/"),
            url.replace(str(mission_id), str(other)),
            url.replace(str(mission_id), str(uuid4())),
        ):
            denied = await client.get(wrong, params=parameter)
            assert denied.status_code == 404
            assert receipt.record_sha256 not in denied.text
        assert (
            await client.get(url, params={"receipt_sha256": "0" * 64})
        ).status_code == 409
        assert (await client.get(url)).status_code == 422
        assert path.read_bytes() == before
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("UPDATE pentest_scan_evidence SET stdout_xml=?", (b"tampered",))
        assert (await client.get(url, params=parameter)).status_code == 409
