import os

from flask import Flask
from sqlalchemy import text
from app.config import config_by_name
from app.extensions import db, jwt, cors


def create_app(config_name: str | None = None) -> Flask:
    """Application factory — creates and configures the Flask app."""

    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # ── Initialize extensions ─────────────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # ── JWT token blocklist (for logout) ──────────────────────────────────
    from app.routes.auth import is_token_revoked

    jwt.token_in_blocklist_loader(is_token_revoked)

    # ── Register blueprints ───────────────────────────────────────────────
    from app.routes.auth import auth_bp
    from app.routes.health import health_bp
    from app.routes.predict import predict_bp
    from app.routes.explain import explain_bp
    from app.routes.blockchain import blockchain_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(explain_bp)
    app.register_blueprint(blockchain_bp)

    # ── Create database tables ────────────────────────────────────────────
    with app.app_context():
        from app.models.user import User  # noqa: F401
        from app.models.prediction import Prediction  # noqa: F401

        db.create_all()

        # Add explanation column if missing (e.g. existing DB before this feature)
        if "sqlite" in (db.engine.url.drivername or ""):
            try:
                db.session.execute(
                    text("ALTER TABLE predictions ADD COLUMN explanation TEXT")
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
                # Column likely already exists

    # ── Initialize blockchain service ─────────────────────────────────────
    try:
        from app.services.blockchain_service import init_blockchain

        ganache_url = app.config.get("GANACHE_URL", "")
        if ganache_url:
            with app.app_context():
                init_blockchain(ganache_url)
    except Exception as e:
        app.logger.warning(f"Blockchain init skipped: {e}")

    return app
