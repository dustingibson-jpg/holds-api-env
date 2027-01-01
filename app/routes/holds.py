from datetime import datetime, timedelta, timezone
from flask import Blueprint, g, jsonify, request
from app.auth_utils import require_auth
from app.store import store, utc_now_iso

holds_bp = Blueprint("holds", __name__, url_prefix="/holds")

VALID_STATES = {"held", "confirmed", "expired", "cancelled"}


def _refresh_expiration(hold: dict) -> dict:
    if hold["state"] == "held":
        expires_at = datetime.fromisoformat(hold["expires_at"])
        if datetime.now(timezone.utc) >= expires_at:
            hold["state"] = "expired"
            hold["updated_at"] = utc_now_iso()
    return hold


@holds_bp.get("")
@require_auth
def list_holds():
    state_filter = request.args.get("state")
    if state_filter and state_filter not in VALID_STATES:
        return jsonify({"error": "invalid state filter"}), 400

    user_holds = []
    for hold in store.holds.values():
        if hold["owner_id"] != g.current_user["id"]:
            continue
        _refresh_expiration(hold)
        if state_filter and hold["state"] != state_filter:
            continue
        user_holds.append(hold)

    return jsonify({"holds": user_holds}), 200


@holds_bp.post("")
@require_auth
def create_hold():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    event_id = data.get("event_id")
    seats = data.get("seats")
    ttl_seconds = data.get("ttl_seconds", 300)

    if not isinstance(event_id, str) or not event_id.strip():
        return jsonify({"error": "event_id is required"}), 400
    if not isinstance(seats, list) or not seats or not all(isinstance(s, str) and s.strip() for s in seats):
        return jsonify({"error": "seats must be a non-empty list of seat IDs"}), 400
    if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or not (10 <= ttl_seconds <= 3600):
        return jsonify({"error": "ttl_seconds must be an integer between 10 and 3600"}), 400

    idem_key = request.headers.get("Idempotency-Key", "").strip()
    fingerprint = (event_id.strip(), tuple(sorted(s.strip() for s in seats)), ttl_seconds)

    if idem_key:
        existing = store.idempotency.get((g.current_user["id"], idem_key))
        if existing:
            if existing["fingerprint"] != fingerprint:
                return jsonify({"error": "idempotency key payload mismatch"}), 400
            hold = _refresh_expiration(store.holds[existing["hold_id"]])
            return jsonify(hold), 200

    now = datetime.now(timezone.utc)
    hold = {
        "id": store.new_id("hld"),
        "owner_id": g.current_user["id"],
        "event_id": event_id.strip(),
        "seats": [s.strip() for s in seats],
        "state": "held",
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=ttl_seconds)).isoformat(),
    }
    store.holds[hold["id"]] = hold

    if idem_key:
        store.idempotency[(g.current_user["id"], idem_key)] = {
            "hold_id": hold["id"],
            "fingerprint": fingerprint,
        }

    return jsonify(hold), 201


@holds_bp.get("/<hold_id>")
@require_auth
def get_hold(hold_id: str):
    hold = store.holds.get(hold_id)
    if not hold:
        return jsonify({"error": "hold not found"}), 404
    if hold["owner_id"] != g.current_user["id"]:
        return jsonify({"error": "forbidden"}), 403

    return jsonify(_refresh_expiration(hold)), 200


@holds_bp.patch("/<hold_id>")
@require_auth
def update_hold(hold_id: str):
    hold = store.holds.get(hold_id)
    if not hold:
        return jsonify({"error": "hold not found"}), 404
    if hold["owner_id"] != g.current_user["id"]:
        return jsonify({"error": "forbidden"}), 403

    _refresh_expiration(hold)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    target_state = data.get("state")
    if target_state not in {"confirmed", "cancelled"}:
        return jsonify({"error": "state must be 'confirmed' or 'cancelled'"}), 400

    if hold["state"] != "held":
        return jsonify({"error": f"cannot transition hold from '{hold['state']}' to '{target_state}'"}), 400

    hold["state"] = target_state
    hold["updated_at"] = utc_now_iso()
    return jsonify(hold), 200


@holds_bp.delete("/<hold_id>")
@require_auth
def delete_hold(hold_id: str):
    hold = store.holds.get(hold_id)
    if not hold:
        return jsonify({"error": "hold not found"}), 404
    if hold["owner_id"] != g.current_user["id"]:
        return jsonify({"error": "forbidden"}), 403

    _refresh_expiration(hold)
    if hold["state"] == "confirmed":
        return jsonify({"error": "confirmed holds cannot be deleted"}), 400

    hold["state"] = "cancelled"
    hold["updated_at"] = utc_now_iso()
    return "", 204
