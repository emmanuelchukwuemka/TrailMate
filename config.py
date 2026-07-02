import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _normalize_db_uri(raw_uri):
    """Render/Heroku-style providers hand out 'postgres://' URLs, but
    SQLAlchemy 1.4+/2.x requires the 'postgresql://' scheme."""
    if raw_uri.startswith("postgres://"):
        return raw_uri.replace("postgres://", "postgresql://", 1)
    return raw_uri


# Render sets this env var to "true" on every deployed service.
IS_RENDER = os.environ.get("RENDER") is not None


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    SQLALCHEMY_DATABASE_URI = _normalize_db_uri(
        os.environ.get(
            "DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "instance", "tourguide.db")
        )
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = (
        {"pool_pre_ping": True, "pool_recycle": 280}
        if not SQLALCHEMY_DATABASE_URI.startswith("sqlite")
        else {}
    )

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "webapp", "static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # Harden session/remember-me cookies once served over HTTPS (Render terminates TLS for us).
    SESSION_COOKIE_SECURE = IS_RENDER
    REMEMBER_COOKIE_SECURE = IS_RENDER
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1" and not IS_RENDER
