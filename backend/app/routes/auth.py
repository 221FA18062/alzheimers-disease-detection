import re

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
import bcrypt

from app.extensions import db
from app.models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# ── In-memory JWT blocklist (for logout) ──────────────────────────────────────
# In production you'd use Redis. For a capstone demo, a set is fine.
BLOCKLIST: set[str] = set()


def is_token_revoked(jwt_header, jwt_payload: dict) -> bool:
    """Callback used by flask-jwt-extended to check if a token is revoked."""
    return jwt_payload["jti"] in BLOCKLIST


# ── Helpers ───────────────────────────────────────────────────────────────────

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def _validate_register(data: dict) -> str | None:
    """Return an error message if validation fails, else None."""
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not username or len(username) < 3:
        return "Username must be at least 3 characters."
    if not email or not EMAIL_REGEX.match(email):
        return "A valid email is required."
    if not password or len(password) < 6:
        return "Password must be at least 6 characters."
    return None


def _validate_login(data: dict) -> str | None:
    """Return an error message if validation fails, else None."""
    if not data.get("email", "").strip():
        return "Email is required."
    if not data.get("password", ""):
        return "Password is required."
    return None


# ── Routes ────────────────────────────────────────────────────────────────────


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user."""
    data = request.get_json(silent=True) or {}
    error = _validate_register(data)
    if error:
        return jsonify({"error": error}), 400

    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]

    # Check uniqueness
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered."}), 409
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already taken."}), 409

    # Hash password
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    user = User(username=username, email=email, password=hashed.decode("utf-8"))
    db.session.add(user)
    db.session.commit()

    # Auto-login: return token so frontend can redirect to dashboard
    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Registration successful.",
        "access_token": access_token,
        "user": user.to_dict(),
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate and return a JWT."""
    data = request.get_json(silent=True) or {}
    error = _validate_login(data)
    if error:
        return jsonify({"error": error}), 400

    email = data["email"].strip().lower()
    password = data["password"]

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode("utf-8"), user.password.encode("utf-8")):
        return jsonify({"error": "Invalid email or password."}), 401

    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Login successful.",
        "access_token": access_token,
        "user": user.to_dict(),
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Revoke the current JWT."""
    jti = get_jwt()["jti"]
    BLOCKLIST.add(jti)
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Return the current authenticated user's profile."""
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": user.to_dict()}), 200
