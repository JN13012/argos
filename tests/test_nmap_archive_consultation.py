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
from argos.backend.api.routes.results import database
from argos.backend.attack.pentest import nmap_extended
from argos.backend.attack.pentest.job_store import JobStore
from argos.backend.attack.pentest.nmap_extended import project_archive, project_mission
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.pentest.planner import ScanPlan
from argos.backend.core.config import ResultArchiveAccess, ResultSource
from argos.backend.core.lifecycle.archive import Request, State, capture, verify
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
from test_lifecycle_archive import _spec
from test_results_api import IsolatedSettings

FIXTURE = Path(__file__).parent / "fixtures/nmap_qualification/complete.xml"


@pytest.fixture
def receipt_archive(tmp_path):
    root = tmp_path / "source"
    root.mkdir(mode=0o700)
    path = root / "jobs.sqlite3"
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
            b'<script id="private-script" output="PRIVATE_NSE"><unknown/></script>',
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
    grant = ArchiveGrant(root, Path(path.name), uuid4(), frozenset({mission.id}))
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
    [script] = projection["nse"]["value"]
    assert script["scope"] == "port"
    assert script["id"]["value"] == "private-script"
    assert script["output"]["value"] == "PRIVATE_NSE"
    assert projection["diagnostics"] == [
        {"code": "nse_structure_unsupported", "section": "nse"}
    ]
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
        assert "nse" not in view and "reported_xml" not in view
        assert view["diagnostics"] == []
        assert "private-script" not in result.text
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


@pytest.mark.anyio
async def test_mission_and_archive_api_share_redacted_interpretation(
    receipt_archive, monkeypatch
):
    path, grant, mission_id, job_id, receipt = receipt_archive
    other = Mission.draft("Other", "Read only", datetime.now(UTC) + timedelta(hours=1))
    with MissionStore(path) as missions:
        missions.create(
            MissionRecord(
                other,
                TargetScope(("192.0.2.16/32",)),
                frozenset({Action.TCP_CONNECT_SCAN}),
            )
        )
    app = create_app(
        IsolatedSettings(
            result_sources={
                "live": ResultSource(
                    label="Mission",
                    database=path,
                    nmap_missions=frozenset({mission_id, other.id}),
                ),
                "archive": ResultSource(
                    label="Archive",
                    database=path,
                    nmap_archive=ResultArchiveAccess(
                        archive_id=grant.archive_id, missions=frozenset({mission_id})
                    ),
                ),
                "disabled": ResultSource(label="No opt-in", database=path),
            }
        )
    )
    before = path.read_bytes()
    read = nmap_extended.read_nmap
    decoded = []

    def count_read(xml, plan, *, materialize_annotations):
        decoded.append((xml, materialize_annotations))
        return read(xml, plan, materialize_annotations=materialize_annotations)

    monkeypatch.setattr(nmap_extended, "read_nmap", count_read)
    live_path = f"/api/v1/results/live/missions/{mission_id}"
    url = f"{live_path}/evidence/nmap/{job_id}/extended"
    params = {"receipt_sha256": receipt.record_sha256}

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        detail = (await client.get(live_path)).json()
        assert (
            detail["evidence"][0]["extended_url"]
            == f"{url}?receipt_sha256={receipt.record_sha256}"
        )
        # The receipt has a historically empty observation despite confirmed XML ports.
        assert detail["ports"] == []
        assert not decoded
        archived = await client.get(url.replace("/live/", "/archive/"), params=params)
        live = await client.get(url, params=params)
        assert live.status_code == archived.status_code == 200
        assert live.headers["cache-control"] == "no-store"
        assert len(decoded) == 2 and decoded[0] == decoded[1]
        assert decoded[0][1] is False
        previous = archived.json()
        origin = {k: v for k, v in previous["source"].items() if k != "archive_id"}
        assert live.json() == {
            **previous,
            "schema_id": "nmap.mission_summary",
            "source": {**origin, "source_id": "live"},
        }
        assert "PRIVATE_" not in live.text
        assert "private-script" not in live.text
        assert "192.0.2.15" not in live.text
        assert str(path) not in live.text
        for wrong in (
            url.replace("/live/", "/disabled/"),
            url.replace(str(mission_id), str(other.id)),
            url.replace(str(mission_id), str(uuid4())),
            url.replace(str(job_id), str(uuid4())),
        ):
            denied = await client.get(wrong, params=params)
            assert denied.status_code == 404
            assert receipt.record_sha256 not in denied.text
        assert (
            await client.get(url, params={"receipt_sha256": "0" * 64})
        ).status_code == 409
        assert (await client.get(url)).status_code == 422
        assert len(decoded) == 2
        assert path.read_bytes() == before

        # A live source reads the committed version through WAL. The archived
        # source must still reject the very same path as an immutable archive.
        with closing(sqlite3.connect(path)) as writer:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute(
                "UPDATE pentest_scan_evidence SET stdout_xml=?", (b"tampered",)
            )
            current = await client.get(url, params=params)
            assert current.status_code == 200
            assert current.json() == live.json()
            assert (
                await client.get(url.replace("/live/", "/archive/"), params=params)
            ).status_code == 503
            assert len(decoded) == 3
            writer.commit()
            assert (await client.get(url, params=params)).status_code == 409
            assert len(decoded) == 3

        with closing(sqlite3.connect(path)) as db, db:
            db.execute("DELETE FROM pentest_scan_evidence")
        assert (await client.get(url, params=params)).status_code == 409
        assert len(decoded) == 3


def test_a_source_cannot_mix_nmap_access_modes(receipt_archive):
    path, grant, mission_id, _, _ = receipt_archive
    with pytest.raises(ValueError, match="mutually exclusive"):
        ResultSource(
            label="Mixed",
            database=path,
            nmap_missions=frozenset({mission_id}),
            nmap_archive=ResultArchiveAccess(
                archive_id=grant.archive_id, missions=grant.missions
            ),
        )


def test_restored_receipt_uses_the_same_model_and_keeps_owner_references(
    receipt_archive, tmp_path
):
    path, grant, mission_id, job_id, receipt = receipt_archive
    before = path.read_bytes()
    workspace = tmp_path / "workspace"
    workspace.mkdir(mode=0o700)
    request = Request.parse(_spec([("data/jobs.sqlite3", "sqlite", "data")]))
    artifact = capture(workspace, {"data": path.parent}, request, encoding="plain")
    assert (
        verify(workspace, artifact["manifest_id"], restore_into="test")["state"]
        == State.RESTORE_TESTED
    )
    restored_root = workspace / "isolated-test" / "data"
    restored = restored_root / path.name
    restored_grant = replace(grant, root=restored_root, archive_id=uuid4())
    archived = project_archive(
        restored_grant, mission_id, job_id, expected_receipt=receipt.record_sha256
    )
    original = project_archive(
        grant, mission_id, job_id, expected_receipt=receipt.record_sha256
    )
    assert archived == {
        **original,
        "source": {**original["source"], "archive_id": str(restored_grant.archive_id)},
    }
    with database(ResultSource(label="Restored", database=restored)) as web:
        mission = project_mission(
            web.db,
            "restored",
            mission_id,
            job_id,
            expected_receipt=receipt.record_sha256,
        )
    assert mission == {
        **original,
        "source": {
            **{k: v for k, v in original["source"].items() if k != "archive_id"},
            "source_id": "restored",
        },
    }
    page = read_page(restored_grant, mission_id, (PENTEST,))
    assert any(
        ref.sha256 == receipt.record_sha256
        for event in page.events
        for _, ref in event.references
    )
    inventory = inspect(
        restored_root,
        read_inventory,
        selected=(Path(path.name),),
        mission=mission_id,
    )
    assert any(
        entry.content_sha256 == receipt.record_sha256 for entry in inventory.entries
    )
    assert restored.read_bytes() == path.read_bytes() == before
    assert not list(restored_root.glob("jobs.sqlite3-*"))
