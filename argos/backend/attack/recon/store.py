"""Private, hashed snapshots and compact revisions. Recovery never replays work."""

import json
import sqlite3
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from argos.backend.attack.web.contracts import WebErrorCode
from argos.backend.attack.web.receipts import (
    ERRORS,
    WebIntegrityError,
    canonical,
    digest,
)
from argos.backend.core.observability.metrics import RunMetrics

_STATES = frozenset(
    {
        "planned",
        "pending",
        "reserved",
        "running",
        "completed",
        "partial",
        "blocked",
        "stopped",
        "interrupted",
        "cancelled",
        "failed",
        "timed_out",
        "budget_exhausted",
        "skipped",
    }
)
_REASONS = frozenset(
    {
        *ERRORS,
        *_STATES,
        *(error.value for error in WebErrorCode),
        "running",
        "runtime_lost",
        "pipeline_interrupted",
        "runtime_or_storage_error",
        "runtime_or_storage_interrupted",
        "no_signed_ip_mission",
        "ip_approval_or_scope_denied",
        "approval_or_scope_denied",
        "mission_stopped",
        "bounded_pipeline_finished",
        "stop_requested",
        "wildcard_precheck",
        "tool_exit_error",
        "explicit_plan_completed",
        "incomplete_port_observations",
        "duration_budget",
        "tool_or_policy_limit",
        "request_budget",
        "no_eligible_candidates",
        "mission_inactive_or_revoked",
        "inactive",
        "frontier_exhausted",
        "observation_budget",
        "response_limit",
        "coverage_partial",
        "request_or_coverage_incomplete",
        "offline_analysis",
        "owner_supplied_document",
        "worker_cancelled",
        "worker_failed",
        "worker_timed_out",
        "scan_timeout",
        "nmap_output_budget_exceeded",
        "mission_approval_revoked_or_expired",
        "unexpected_scan_error",
    }
)
_NATIVE_REASONS = {
    "Scan timeout": "scan_timeout",
    "Nmap output budget exceeded": "nmap_output_budget_exceeded",
    "Mission approval revoked or expired": "mission_approval_revoked_or_expired",
    "Unexpected scan error": "unexpected_scan_error",
}
_KINDS = frozenset(
    {
        "network",
        "context_plan",
        "context_run",
        "fingerprint",
        "application_map",
        "application_document",
    }
)
_TOOLS = frozenset({"nmap", "html", "gobuster", "ffuf", "html_expansion"})
_REFERENCE_IDS = ("job_id", "plan_id", "mapping_id", "network_run_id", "request_id")
_REFERENCE_HASHES = ("evidence_sha256", "configuration_sha256", "plan_sha256")
_CHANGE_FIELDS = {
    "index",
    "state",
    "component",
    "reason",
    "stop_reason",
    "error",
    *_REFERENCE_IDS,
    *_REFERENCE_HASHES,
}


def _hash(value):
    return (
        isinstance(value, str)
        and len(value) == 64
        and set(value) <= set("0123456789abcdef")
    )


def _code(value, allowed, fallback):
    return value if isinstance(value, str) and value in allowed else fallback


def _facts(value: dict) -> list[dict]:
    def fields(item, index, state, label):
        result = dict(
            index=index, state=_code(state, _STATES, "unknown"), component=label
        )
        for key in ("reason", "stop_reason", "error"):
            reason = item.get(key)
            if reason is not None:
                if isinstance(reason, str):
                    reason = _NATIVE_REASONS.get(reason, reason)
                result[key] = _code(reason, _REASONS, "reason_unavailable")
        for key in _REFERENCE_IDS:
            reference = item.get(key)
            if isinstance(reference, str):
                try:
                    result[key] = str(UUID(reference))
                except ValueError:
                    continue
        for key in _REFERENCE_HASHES:
            sha = item.get(key)
            if _hash(sha):
                result[key] = sha
        return result

    facts = [
        fields(
            value,
            None,
            value.get("status"),
            _code(value.get("kind"), _KINDS, "recon_run"),
        )
    ]
    for index, stage in enumerate(value.get("stages", ())):
        facts.append(
            fields(
                stage,
                index,
                stage.get("state"),
                _code(stage.get("tool"), _TOOLS, "stage"),
            )
        )
        for request in stage.get("requests", ()):
            fact = fields(request, index, request.get("state"), "http_observation")
            if "request_id" in fact:
                facts.append(fact)
    return facts


@dataclass(frozen=True)
class _CommittedFacts:
    run_id: str
    row: tuple[str, str]
    mission_id: str | None
    facts: dict


class ReconStore:
    def __init__(
        self, path, *, readonly=False, archive: sqlite3.Connection | None = None
    ):
        self._owns_connection = archive is None
        self._committed_facts: _CommittedFacts | None = None
        self.db = (
            archive
            if archive is not None
            else sqlite3.connect(
                Path(path).absolute().as_uri()
                + ("?mode=ro" if readonly else "?mode=rw"),
                uri=True,
            )
        )

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self._owns_connection:
            self.db.close()

    def initialize(self):
        with self.db:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS recon_runs "
                "(id TEXT PRIMARY KEY, payload TEXT NOT NULL, sha256 TEXT NOT NULL)"
            )
            self._initialize_history()

    def _initialize_history(self):
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS recon_revisions ("
            "run_id TEXT NOT NULL REFERENCES recon_runs(id), "
            "mission_id TEXT, revision INTEGER NOT NULL, payload TEXT NOT NULL, "
            "sha256 TEXT NOT NULL, PRIMARY KEY(run_id,revision)) WITHOUT ROWID"
        )
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS recon_revisions_mission "
            "ON recon_revisions(mission_id,run_id,revision)"
        )
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS recon_revision_heads ("
            "run_id TEXT PRIMARY KEY REFERENCES recon_runs(id), mission_id TEXT, "
            "revision INTEGER NOT NULL, sha256 TEXT NOT NULL)"
        )
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS recon_revision_heads_mission "
            "ON recon_revision_heads(mission_id,run_id)"
        )

    def _snapshot_row(self, run_id: str):
        return self.db.execute(
            "SELECT payload,sha256 FROM recon_runs WHERE id=?", (run_id,)
        ).fetchone()

    @staticmethod
    def _decode_snapshot(run_id: str, row):
        try:
            value = json.loads(row[0])
            if digest(value) != row[1] or value["id"] != run_id:
                raise ValueError
            return value
        except (ValueError, KeyError, TypeError):
            raise WebIntegrityError("Recon snapshot differs") from None

    def _snapshot(self, run_id: str):
        row = self._snapshot_row(run_id)
        return (self._decode_snapshot(run_id, row), row[1]) if row is not None else None

    def save(self, value, *, metrics: RunMetrics | None = None):
        encoded = canonical(value)
        sha = sha256(encoded.encode()).hexdigest()
        persisted = json.loads(encoded)
        run_id = persisted["id"]
        mission = persisted.get("mission_id")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self._snapshot_row(run_id)
            previous_sha = row[1] if row is not None else None
            cached = self._committed_facts
            previous = None
            old_facts = {}
            if row is not None:
                # Compare the persisted bytes and digest inside the transaction.
                # A concurrent writer or different SQLite representation takes
                # the normal verifier path.
                if cached is not None and cached.run_id == run_id and row == cached.row:
                    previous_mission, old_facts = cached.mission_id, cached.facts
                else:
                    previous = self._decode_snapshot(run_id, row)
                    previous_mission = previous.get("mission_id")
                if previous_mission != mission:
                    raise WebIntegrityError("Recon mission differs")
            # Existing writable databases can reach a checkpoint without initialize().
            if not self.db.execute(
                "SELECT 1 FROM sqlite_schema "
                "WHERE name='recon_revisions' AND type='table'"
            ).fetchone():
                self._initialize_history()
            head = self.db.execute(
                "SELECT revision,payload,sha256,mission_id FROM recon_revisions "
                "WHERE run_id=? ORDER BY revision DESC LIMIT 1",
                (run_id,),
            ).fetchone()
            anchor = self.db.execute(
                "SELECT revision,sha256,mission_id "
                "FROM recon_revision_heads WHERE run_id=?",
                (run_id,),
            ).fetchone()
            if anchor != ((head[0], head[2], head[3]) if head else None):
                raise WebIntegrityError("Recon history head differs")
            if head is not None:
                if (
                    row is None
                    or head[3] != mission
                    or self._verify_revision(
                        run_id, mission, head[0], head[1], head[2]
                    )["snapshot_sha256"]
                    != previous_sha
                ):
                    raise WebIntegrityError("Recon history head differs")
            if row is not None and previous_sha == sha and metrics is None:
                return
            if previous is not None:
                old_facts = {
                    (item["index"], item.get("request_id")): item
                    for item in _facts(previous)
                }
            new_facts = _facts(persisted)
            new_by_key = {
                (item["index"], item.get("request_id")): item for item in new_facts
            }
            changes = [
                item for key, item in new_by_key.items() if item != old_facts.get(key)
            ]
            changes.extend(
                dict(old, state="removed")
                for key, old in old_facts.items()
                if key not in new_by_key
            )
            revision = head[0] + 1 if head else 1
            entry = dict(
                version=1,
                run_id=run_id,
                mission_id=mission,
                revision=revision,
                legacy_anchor=row is not None and head is None,
                previous_revision_sha256=head[2] if head else None,
                previous_snapshot_sha256=previous_sha,
                snapshot_sha256=sha,
                recorded_at=datetime.now(UTC).isoformat(),
                run_state=new_facts[0]["state"],
                changes=changes,
                metrics=asdict(metrics) if metrics else None,
            )
            self.db.execute(
                "INSERT INTO recon_runs VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET "
                "payload=excluded.payload, sha256=excluded.sha256",
                (run_id, encoded, sha),
            )
            history_payload = canonical(entry)
            history_sha = sha256(history_payload.encode()).hexdigest()
            self.db.execute(
                "INSERT INTO recon_revisions "
                "(run_id,mission_id,revision,payload,sha256) VALUES(?,?,?,?,?)",
                (run_id, mission, revision, history_payload, history_sha),
            )
            self.db.execute(
                "INSERT INTO recon_revision_heads VALUES(?,?,?,?) ON CONFLICT(run_id) "
                "DO UPDATE SET revision=excluded.revision,sha256=excluded.sha256",
                (run_id, mission, revision, history_sha),
            )
        # Publish the cache only after commit. Keep a single bounded entry.
        self._committed_facts = (
            _CommittedFacts(run_id, (encoded, sha), mission, new_by_key)
            if len(encoded) <= 1024**2 and (mission is None or isinstance(mission, str))
            else None
        )

    @staticmethod
    def _verify_revision(run_id, mission, revision, payload, sha):
        try:
            entry = json.loads(payload)
            if (
                entry.keys()
                != {
                    "version",
                    "run_id",
                    "mission_id",
                    "revision",
                    "legacy_anchor",
                    "previous_revision_sha256",
                    "previous_snapshot_sha256",
                    "snapshot_sha256",
                    "recorded_at",
                    "run_state",
                    "changes",
                    "metrics",
                }
                or digest(entry) != sha
                or type(entry["version"]) is not int
                or entry["version"] != 1
                or entry["run_id"] != run_id
                or entry["mission_id"] != mission
                or type(entry["revision"]) is not int
                or entry["revision"] != revision
                or type(entry["legacy_anchor"]) is not bool
                or datetime.fromisoformat(entry["recorded_at"]).utcoffset() is None
                or entry["run_state"] not in _STATES | {"unknown"}
                or not _hash(entry["snapshot_sha256"])
                or any(
                    entry[key] is not None and not _hash(entry[key])
                    for key in ("previous_revision_sha256", "previous_snapshot_sha256")
                )
                or type(entry["changes"]) is not list
            ):
                raise ValueError
            for change in entry["changes"]:
                if (
                    type(change) is not dict
                    or not change.keys() <= _CHANGE_FIELDS
                    or change["index"] is not None
                    and (type(change["index"]) is not int or change["index"] < 0)
                    or change["state"] not in _STATES | {"unknown", "removed"}
                    or change["component"]
                    not in _KINDS | _TOOLS | {"recon_run", "stage", "http_observation"}
                    or any(
                        change[key] not in _REASONS | {"reason_unavailable"}
                        for key in ("reason", "error", "stop_reason")
                        if key in change
                    )
                    or any(
                        not _hash(change[key])
                        for key in _REFERENCE_HASHES
                        if key in change
                    )
                    or any(
                        str(UUID(change[key])) != change[key]
                        for key in _REFERENCE_IDS
                        if key in change
                    )
                ):
                    raise ValueError
            if entry["metrics"] is not None:
                RunMetrics.from_dict(entry["metrics"])
            return entry
        except (ValueError, KeyError, TypeError, AttributeError):
            raise WebIntegrityError("Recon revision differs") from None

    def revisions(self, mission_id: UUID):
        """Yield verified compact revisions scoped to this mission."""
        mission = str(mission_id)
        for (run_id,) in self.db.execute(
            "SELECT run_id FROM recon_revision_heads WHERE mission_id=? "
            "UNION SELECT run_id FROM recon_revisions WHERE mission_id=?",
            (mission, mission),
        ):
            current = self._snapshot(run_id)
            if current is None or current[0].get("mission_id") != mission:
                raise WebIntegrityError("Recon revision mission differs")
            previous_sha, snapshot_sha, last_revision = None, None, 0
            verified = []
            rows = self.db.execute(
                "SELECT revision,payload,sha256,mission_id FROM recon_revisions "
                "WHERE run_id=? ORDER BY revision",
                (run_id,),
            )
            for index, (revision, payload, sha, owner) in enumerate(rows, 1):
                entry = self._verify_revision(run_id, mission, revision, payload, sha)
                if (
                    owner != mission
                    or revision != index
                    or entry["previous_revision_sha256"] != previous_sha
                    or entry["legacy_anchor"]
                    is not (
                        index == 1 and entry["previous_snapshot_sha256"] is not None
                    )
                    or (index > 1 and entry["previous_snapshot_sha256"] != snapshot_sha)
                ):
                    raise WebIntegrityError("Recon revision chain differs")
                previous_sha, snapshot_sha = sha, entry["snapshot_sha256"]
                last_revision = revision
                verified.append((sha, entry))
            head = self.db.execute(
                "SELECT revision,sha256,mission_id "
                "FROM recon_revision_heads WHERE run_id=?",
                (run_id,),
            ).fetchone()
            if (
                snapshot_sha != current[1]
                or head is None
                or tuple(head) != (last_revision, previous_sha, mission)
            ):
                raise WebIntegrityError("Recon snapshot and history differ")
            yield from verified

    def get(self, run_id: UUID):
        saved = self._snapshot(str(run_id))
        if saved is None:
            raise ValueError("Unknown recon run")
        return saved[0]

    def reconcile(self):
        for row in self.db.execute("SELECT id FROM recon_runs").fetchall():
            value = self.get(UUID(row[0]))
            if value["status"] == "running":
                value.update(status="interrupted", reason="runtime_lost")
                for stage in value["stages"]:
                    if stage["state"] == "running":
                        stage.update(state="interrupted", reason="runtime_lost")
                self.save(value)
