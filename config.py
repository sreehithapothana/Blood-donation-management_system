"""
config.py — Application Configuration
======================================
Defines configuration classes for different environments.
The app factory (app.py) selects the right config at startup.

Pattern used: Class-based config with inheritance
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file before accessing os.environ
load_dotenv()

# Resolve the absolute path of this file's directory (project root)
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base configuration class.
    All shared settings go here. Child classes override what they need.
    """

    # ── SECURITY ────────────────────────────────────────────────────────────────
    # SECRET_KEY is used by Flask to:
    #   1. Sign session cookies (prevents tampering)
    #   2. Protect WTForms CSRF tokens
    # NEVER hardcode this in production — always load from environment.
    SECRET_KEY = os.environ.get("SECRET_KEY") or "fallback-dev-secret-key-change-in-prod"

    # ── DATABASE ─────────────────────────────────────────────────────────────────
    # SQLAlchemy connection string.
    # "sqlite:///" + path  →  relative SQLite file path
    # Can be swapped for PostgreSQL/MySQL in production via env var DATABASE_URL
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "sqlite:///" + os.path.join(basedir, "instance", "bloodlink_system.db")
    )

    # Disable modification tracking — saves memory, not needed with SQLAlchemy 2.x
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── SESSION ──────────────────────────────────────────────────────────────────
    # Sessions in Flask store data (like logged-in admin ID) on the CLIENT side
    # as a signed, encrypted cookie.  The SECRET_KEY encrypts the cookie value.

    # SESSION_PERMANENT = False → session cookie expires when browser closes
    SESSION_PERMANENT = False

    # SESSION_TYPE = "filesystem" would store sessions server-side (needs flask-session)
    # We use the default cookie-based sessions here (built into Flask).

    # ── FLASK-WTF CSRF ───────────────────────────────────────────────────────────
    # CSRF protection is ON by default with Flask-WTF.
    # This setting is kept explicit for clarity.
    WTF_CSRF_ENABLED = True

    # ── ADMIN DEFAULTS ───────────────────────────────────────────────────────────
    # Default admin credentials used during DB initialization.
    # Override via environment variables in production.
    DEFAULT_ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME") or "admin"
    DEFAULT_ADMIN_EMAIL    = os.environ.get("ADMIN_EMAIL")    or "admin@bloodlink.com"
    DEFAULT_ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or "admin123"


class DevelopmentConfig(Config):
    """
    Development environment.
    DEBUG=True enables:
      - Auto-reload on file changes
      - Detailed error pages (Werkzeug debugger)
      - SQL query logging to console
    """
    DEBUG = True
    SQLALCHEMY_ECHO = True  # Print every SQL query to terminal (helpful for learning)


class TestingConfig(Config):
    """
    Testing environment.
    Uses an in-memory SQLite DB so tests don't touch real data.
    TESTING=True disables error catching so exceptions propagate to the test.
    """
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False  # Disable CSRF for easier test form submission


class ProductionConfig(Config):
    """
    Production environment.
    DEBUG is off, SQLALCHEMY_ECHO is off.
    DATABASE_URL must be set as an environment variable.
    """
    DEBUG = False
    SQLALCHEMY_ECHO = False


# ── CONFIG SELECTOR DICTIONARY ───────────────────────────────────────────────
# Used in app.py:  app.config.from_object(config_map[env_name])
config_map = {
    "development": DevelopmentConfig,
    "testing":     TestingConfig,
    "production":  ProductionConfig,
    "default":     DevelopmentConfig,
}

# Backward-compat alias — used by app/__init__.py
config_options = config_map
