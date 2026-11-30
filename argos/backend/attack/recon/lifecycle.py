"""Recon snapshot and revision compatibility metadata."""

import sqlite3
from dataclasses import replace
from uuid import UUID

from argos.backend.core.lifecycle.inventory import (
    Compatibility,
    Dependency,
    Entry,
    opaque,
)

from .store import ReconStore

RISKS = (
    "recon_pre_c2_snapshot_without_revision",
    "recon_pre_c2_run_without_head",
)


def inspect_runs(db, tables, source, mission, mission_entry):
    compatibility = Compatibility(
        schema="recon_snapshot_v1",
        write="blocked",
        reasons=(*RISKS, "writer_unattested"),
    )
    entries, links = [], []
    current_format = {"recon_revisions", "recon_revision_heads"} & tables
    if current_format and len(current_format) != 2:
        return entries, links, replace(compatibility, read="inconsistent")
    # The owner is only stored inside the canonical snapshot for legacy runs.
    with ReconStore(":memory:", archive=db) as store:
        if mission is None:
            rows = db.execute("SELECT id FROM recon_runs")
        else:
            rows = db.execute(
                "SELECT id FROM recon_runs WHERE CASE WHEN json_valid(payload) "
                "THEN json_extract(payload,'$.mission_id') END=?",
                (str(mission),),
            )
        selected = [row[0] for row in rows]
        owners: dict[UUID, dict[str, list[dict]]] = {}
        for key in selected:
            try:
                run_id = UUID(key)
                run = store.get(run_id)
                owner = UUID(run["mission_id"])
            except (TypeError, AttributeError, KeyError, ValueError):
                compatibility = replace(compatibility, read="inconsistent")
                continue
            run_id_text = str(run_id)
            state = run.get("status")
            if state not in {
                "running",
                "interrupted",
                "completed",
                "failed",
                "partial",
                "cancelled",
            }:
                state = "unknown"
            if current_format and owner not in owners:
                chains: dict[str, list[dict]] = {}
                try:
                    for sha, revision in store.revisions(owner):
                        chains.setdefault(revision["run_id"], []).append(
                            {**revision, "head_sha256": sha}
                        )
                except (TypeError, KeyError, ValueError, sqlite3.Error):
                    compatibility = replace(compatibility, read="inconsistent")
                owners[owner] = chains
            history = owners.get(owner, {}).get(run_id_text, [])
            last = history[-1] if history else None
            item_compatibility = replace(
                compatibility,
                read="verified"
                if last
                else (
                    "inconsistent"
                    if compatibility.read == "inconsistent"
                    else "recognized"
                ),
                generation=last["head_sha256"] if last else None,
                history="partial"
                if history and history[0]["legacy_anchor"]
                else "unknown",
                reader="recon.store.v1",
                reasons=(*compatibility.reasons, "no_independent_history_reference")
                if last
                else (*compatibility.reasons, "recon_head_unavailable"),
            )
            item = Entry(
                opaque(source.id, "recon.run", str(owner), run_id_text),
                source.root_id,
                source.relative_path,
                "state",
                source.uid,
                owner="recon",
                state=state,
                mission_id=str(owner),
                last_activity=last["recorded_at"] if last else None,
                format="sqlite-row",
                version="recon_snapshot_v1",
                verification="verified" if last else "snapshot_only",
                compatibility=item_compatibility,
                historical=source.historical or not last,
            )
            entries.append(item)
            links.append(
                Dependency(
                    item.id,
                    mission_entry(owner),
                    "belongs_to",
                    str(owner),
                    resolution="recorded",
                    reason=None,
                )
            )

    if compatibility.read != "inconsistent":
        compatibility = replace(
            compatibility,
            generation="revision_tables_present" if current_format else "legacy_layout",
            read="recognized",
            reader="recon.store.v1",
        )
    return entries, links, compatibility
