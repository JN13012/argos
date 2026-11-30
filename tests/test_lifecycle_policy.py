import io
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from argos.backend.core.lifecycle.policy import (
    Authority,
    instant,
    simulate,
    verify_plan,
)
from argos.cli import main

from test_lifecycle import _MISSION, _OTHER, _SECRET, _database, _root, _snapshot


def test_simulation_requires_attestation_and_suggests_review_at_30_days(tmp_path):
    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3", add_other=False)
    snapshot = _snapshot(root, data_layout=True, selected=(Path(path.name),))
    mission = next(e for e in snapshot.entries if e.kind == "mission")
    pins: list[dict[str, str]] = []
    policy = dict(
        schema_version=1,
        pins=pins,
        test_missions=[
            {"mission_id": str(_MISSION), "last_activity": "2026-10-31T00:00:00Z"},
        ],
    )
    at = instant("2026-11-30T00:00:00Z")
    metadata = Authority.parse(policy)
    plan = simulate(snapshot, at, metadata)
    decision = next(e for e in plan["decisions"] if e["object_id"] == mission.id)
    assert decision["effect"] == "review_retention"
    assert decision["estimated_reclaimable_bytes"] == 0
    assert "removal_disabled" in decision["blocking_reasons"]
    assert plan == simulate(snapshot, at, metadata)
    assert verify_plan(plan)
    assert not verify_plan({**plan, "as_of": "2026-12-01T00:00:00Z"})
    pins.append(
        {
            "object_id": mission.id,
            "author": str(uuid4()),
            "reason": "reproducibility",
            "recorded_at": "2026-11-30T00:00:00Z",
        }
    )
    pinned = simulate(snapshot, at, Authority.parse(policy))
    decision = next(e for e in pinned["decisions"] if e["object_id"] == mission.id)
    assert decision["effect"] == "retain"
    assert "pinned" in decision["protections"]
    assert pinned["sha256"] != plan["sha256"]


def test_active_and_unknown_mission_are_protected(tmp_path):
    root = _root(tmp_path)
    path = _database(root / "missions.sqlite3")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "UPDATE pentest_missions SET state=? WHERE id=?", (_SECRET, str(_MISSION))
        )
    snapshot = _snapshot(root)
    missions = {e.mission_id: e.id for e in snapshot.entries if e.kind == "mission"}
    plan = simulate(snapshot, instant("2026-11-30T00:00:00Z"))
    protections = {d["object_id"]: d["protections"] for d in plan["decisions"]}
    assert "active" in protections[missions[str(_OTHER)]]
    assert "state_indeterminate" in protections[missions[str(_MISSION)]]
    assert _SECRET not in json.dumps(snapshot.document())
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "UPDATE pentest_missions SET state='paused' WHERE id=?", (str(_OTHER),)
        )
    current = simulate(_snapshot(root), instant("2026-11-30T00:00:00Z"))
    assert "active" in next(
        d["protections"]
        for d in current["decisions"]
        if d["object_id"] == missions[str(_OTHER)]
    )


def test_cli_defaults_explicit_selection_and_verify(tmp_path, monkeypatch, capsys):
    root = _root(tmp_path)
    directory = root / "missions"
    directory.mkdir(mode=0o700)
    _database(directory / "missions.sqlite3")
    monkeypatch.setenv("ARGOS_DATA_HOME", str(root))
    assert main(["data", "inventory", "--mission-id", str(_MISSION)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["issues"] == []
    assert [e["mission_id"] for e in output["entries"]] == [str(_MISSION)]
    assert (
        main(
            [
                "data",
                "simulate",
                "--root",
                str(root),
                "--db",
                "missions/missions.sqlite3",
                "--as-of",
                "2026-11-30T00:00:00Z",
            ]
        )
        == 0
    )
    plan = json.loads(capsys.readouterr().out)
    assert verify_plan(plan)
    raw = io.BytesIO(json.dumps(plan).encode("utf-8"))
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(raw))
    assert main(["data", "verify-plan"]) == 0
    assert json.loads(capsys.readouterr().out) == {"valid": True}
    assert (
        main(["data", "inventory", "--root", str(root), "--db", "../outside.sqlite"])
        == 1
    )
    assert "outside" not in capsys.readouterr().err


def test_verify_plan_bounds_input_reads(monkeypatch, capsys):
    class Input:
        def read(self, size):
            assert size == 1025
            return b" " * size

    class Stdin:
        buffer = Input()

    monkeypatch.setattr(sys, "stdin", Stdin())
    assert main(["data", "verify-plan", "--max-bytes", "1024"]) == 1
    assert "invalid or unsafe" in capsys.readouterr().err
    assert main(["data", "verify-plan", "--max-bytes", "0"]) == 1
