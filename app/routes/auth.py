from uuid import uuid4
from flask import Blueprint, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from app.auth_utils import require_auth
from app.store import store, utc_now_iso

auth_bp = Blueprint("auth", __name__)


def _public_profile(user: dict) -> dict:
    return {
        "id": user["id"],
        "email": user["email"],
        "name": user["name"],
        "status": user["status"],
        "created_at": user["created_at"],
    }


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    name = (data.get("name") or "").strip()

    if "@" not in email or len(password) < 8:
        return jsonify({"error": "valid email and password (min 8 chars) required"}), 400

    if email in store.users_by_email:
        return jsonify({"error": "email already registered"}), 400

    user = {
        "id": store.new_id("usr"),
        "email": email,
        "name": name or email.split("@")[0],
        "password_hash": generate_password_hash(password, method="pbkdf2:sha256"),
        "status": "active",
        "created_at": utc_now_iso(),
    }
    store.users_by_email[email] = user
    store.users_by_id[user["id"]] = user
    return jsonify(_public_profile(user)), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = store.users_by_email.get(email)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "invalid credentials"}), 401

    if user["status"] != "active":
        return jsonify({"error": "account is suspended"}), 403

    token = f"tok_{uuid4().hex}"
    store.tokens[token] = user["id"]
    return jsonify({"access_token": token, "token_type": "Bearer", "user": _public_profile(user)}), 200


@auth_bp.get("/profile")
@require_auth
def get_profile():
    return jsonify(_public_profile(g.current_user)), 200


@auth_bp.patch("/profile")
@require_auth
def update_profile():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    disallowed = {"id", "email", "password_hash", "status", "created_at"}
    if disallowed.intersection(data.keys()):
        return jsonify({"error": "cannot modify immutable profile fields"}), 400

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "name must be a non-empty string"}), 400
        g.current_user["name"] = name.strip()

    return jsonify(_public_profile(g.current_user)), 200
