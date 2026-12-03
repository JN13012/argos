"""Verify enumeration stage references against their owning HTTP observation."""

from argos.backend.attack.web.receipts import WebIntegrityError, digest

ENUMERATORS = frozenset({"gobuster", "ffuf"})
ROLES = ("entry", "control", "unknown")
DELIVERY_STATES = ("unknown", "not_attempted", "socket_written", "interrupted")
REFUSALS = (
    "mission_inactive",
    "approval_invalid",
    "scope_denied",
    "effect_denied",
    "dns_denied",
    "budget_exhausted",
)


def verify_stage_request(
    item,
    request,
    row,
    proof,
    *,
    mission_id,
    configuration_sha256=None,
    owner_id=None,
    current=False,
):
    """Compare every saved copy; old references may omit optional fields."""
    expected = {
        "url_sha256": digest(request.url),
        "state": row["state"],
        "error": row["error"],
        "response": proof["response"] if proof else None,
    }
    if (
        request.mission_id != mission_id
        or request.method != "GET"
        or item.get("request_id") != str(request.request_id)
        or "evidence_sha256" not in item
        or item["evidence_sha256"] != (row["evidence_sha256"] if proof else None)
        or configuration_sha256 is not None
        and row["configuration_sha256"] != configuration_sha256
        or owner_id is not None
        and row["owner_id"] != owner_id
        or any(key in item and item[key] != value for key, value in expected.items())
    ):
        raise WebIntegrityError("Enumeration HTTP observation differs")

    role = item.get("enumeration_role", "unknown")
    delivery = item.get("delivery", "unknown")
    if (
        role not in ROLES
        or delivery not in DELIVERY_STATES
        or ("enumeration_role" in item) != ("delivery" in item)
        or current
        and "enumeration_role" not in item
        or "enumeration_role" in item
        and not expected.keys() <= item.keys()
        or delivery in {"socket_written", "interrupted"}
        and (not proof or not proof.get("tool_response"))
    ):
        raise WebIntegrityError("Enumeration role or delivery differs")
    return role, delivery


def has_current_observations(stage):
    if "observation_version" not in stage:
        return False
    version = stage["observation_version"]
    if type(version) is not int or version != 1:
        raise WebIntegrityError("Unsupported enumeration observation version")
    return True


def availability(row, proof):
    if proof and proof["response"] is not None:
        return "response_available"
    if row["state"] in {"cancelled", "interrupted"}:
        return "interrupted"
    if row["error"] in REFUSALS:
        return "refused"
    if proof and proof["dispatch"] == "not_started":
        return "not_dispatched"
    return "unknown"
