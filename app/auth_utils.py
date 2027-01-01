from functools import wraps
from flask import g, jsonify, request
from app.store import store


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid bearer token"}), 401

        token = header.removeprefix("Bearer ").strip()
        user_id = store.tokens.get(token)
        if not user_id or user_id not in store.users_by_id:
            return jsonify({"error": "invalid or expired token"}), 401

        g.current_user = store.users_by_id[user_id]
        return fn(*args, **kwargs)

    return wrapper
