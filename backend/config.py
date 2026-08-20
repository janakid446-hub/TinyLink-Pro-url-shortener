import os
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "tinylink-pro-dev-secret")
    if os.environ.get("FLASK_ENV") == "production" and SECRET_KEY == "tinylink-pro-dev-secret":
        raise RuntimeError("Set SECRET_KEY in production.")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'tinylink.db'}"
    )
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    ALLOW_PRIVATE_URLS = os.environ.get("ALLOW_PRIVATE_URLS") == "1"
    BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

    if BASE_URL:
        parsed_base_url = urlparse(BASE_URL)
        if parsed_base_url.scheme not in {"http", "https"} or not parsed_base_url.netloc:
            raise RuntimeError("BASE_URL must be a full HTTP or HTTPS URL.")
