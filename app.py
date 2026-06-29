"""
app.py — Flask Application Factory & Initialization
=====================================================
This is the heart of the project.  It:
  1. Creates the Flask app instance
  2. Binds all extensions (SQLAlchemy, Migrate, CSRF)
  3. Registers all Blueprints (route groups)
  4. Provides the database initialization helper
  5. Creates the default admin account on first run

Run the app:
    python app.py                   ← development server
    flask run                       ← alternative via Flask CLI

Design Pattern Used → APPLICATION FACTORY
  Why not just write app = Flask(__name__) at module level?
  - The factory pattern lets you create multiple app instances
    (e.g., one for production, one for testing with different DBs).
  - Extensions are initialized once, then bound per app instance.
  - Prevents circular imports: models/routes import 'db' from here,
    not from the app itself.
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

# ── Extension instances created OUTSIDE the factory ─────────────────────────
# They are bound to the app INSIDE create_app() using .init_app(app).
# This allows models.py to import `db` without importing the whole app object.
db     = SQLAlchemy()    # ORM — maps Python classes ↔ database tables
migrate = Migrate()       # Handles schema migrations (alembic under the hood)
csrf    = CSRFProtect()   # Adds CSRF tokens to all POST forms automatically


def create_app(config_name: str = "default") -> Flask:
    """
    Application Factory Function.

    Args:
        config_name: Key into config_map dict ('development', 'testing', 'production')

    Returns:
        Configured Flask application instance.

    Steps performed:
        1. Instantiate Flask
        2. Load config from config.py
        3. Ensure instance/ directory exists (holds SQLite DB file)
        4. Bind db, migrate, csrf to the app
        5. Import and register blueprints
        6. Register error handlers
        7. Create tables and seed default admin on first run
    """

    # ── Step 1: Create the Flask instance ────────────────────────────────────
    # __name__  → tells Flask where to find templates/static relative to this file
    # instance_relative_config=True → looks for instance/config.py for overrides
    app = Flask(__name__, instance_relative_config=True)

    # ── Step 2: Load configuration ────────────────────────────────────────────
    from config import config_map
    app.config.from_object(config_map[config_name])

    # ── Step 3: Ensure instance folder exists ─────────────────────────────────
    # The SQLite DB lives at  instance/blood_donation.db
    # Flask does NOT create this directory automatically.
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass  # Already exists

    # ── Step 4: Initialize extensions with the app ────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # ── Step 5: Register Blueprints ───────────────────────────────────────────
    # Blueprints group related routes.  Each blueprint is a mini Flask app.
    # url_prefix scopes all routes in that blueprint under a common path.
    #
    # Example:
    #   donors_bp has a route "/add"  →  accessible at  /donors/add
    #   requests_bp has a route "/"   →  accessible at  /requests/

    from app.routes.main     import main_bp
    from app.routes.donors   import donors_bp
    from app.routes.requests import requests_bp
    from app.routes.admin    import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(donors_bp,   url_prefix="/donors")
    app.register_blueprint(requests_bp, url_prefix="/requests")
    app.register_blueprint(admin_bp,    url_prefix="/admin")

    # ── Step 6: Register Error Handlers ──────────────────────────────────────
    from app.routes.main import page_not_found, internal_error
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(500, internal_error)

    # ── Step 7: Initialize DB & Seed Default Admin ────────────────────────────
    # app_context() makes db, session, g available outside request context
    with app.app_context():
        _initialize_database(app)

    return app


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _initialize_database(app: Flask) -> None:
    """
    Creates all DB tables if they don't exist, then seeds required startup data.

    Called once per app start inside app_context.

    Why db.create_all() instead of flask db upgrade?
      - db.create_all() is simpler for new projects and college demos.
      - It creates tables from your model definitions immediately.
      - Flask-Migrate (flask db upgrade) is better for production because it
        tracks schema changes incrementally without dropping data.
    """
    # Import models HERE (inside function) to avoid circular imports.
    # models.py imports `db` from this file; importing models at top-level
    # would cause a circular dependency: app.py → models.py → app.py
    # Import models from the app package (app/models.py) — same db instance
    from app.models import Admin, BloodStock, BLOOD_GROUPS


    # Create all tables defined by SQLAlchemy models
    db.create_all()

    # ── Seed: Default Admin Account ───────────────────────────────────────────
    # Creates the first admin account if no admins exist in the DB.
    # Credentials come from config (environment variables in production).
    if Admin.query.count() == 0:
        admin = Admin(
            username=app.config["DEFAULT_ADMIN_USERNAME"],
            email=app.config["DEFAULT_ADMIN_EMAIL"],
            role="superadmin",
        )
        admin.set_password(app.config["DEFAULT_ADMIN_PASSWORD"])
        db.session.add(admin)
        print(f"[DB INIT] Default admin created: {admin.username}")

    # ── Seed: Blood Stock Rows ────────────────────────────────────────────────
    # Ensures all 8 blood group rows exist in blood_stock table.
    # Uses INSERT OR IGNORE pattern: only add if blood_group doesn't exist yet.
    for group in BLOOD_GROUPS:
        if not BloodStock.query.filter_by(blood_group=group).first():
            db.session.add(BloodStock(blood_group=group, units_available=0))
            print(f"[DB INIT] Initialized stock row for {group}")

    db.session.commit()


# ─────────────────────────────────────────────────────────────────────────────
# SESSION UTILITY FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────
# These helper functions are imported by routes to manage admin login state.
# Keeping session logic here (not scattered across routes) makes it easier
# to change the session strategy later (e.g., JWT tokens, Flask-Login).

def login_admin(session, admin_id: int, username: str) -> None:
    """
    Store admin identity in Flask session after successful login.

    Flask session is a signed, encrypted cookie sent to the browser.
    The SECRET_KEY signs it → any tampering is detected automatically.

    Args:
        session:    Flask's session proxy (imported as `from flask import session`)
        admin_id:   The Admin.id primary key
        username:   Admin's username (for display in templates)
    """
    session["admin_id"]       = admin_id
    session["admin_username"] = username
    session["logged_in"]      = True


def logout_admin(session) -> None:
    """
    Clears all session data on logout.
    session.clear() removes all keys, invalidating the session cookie.
    """
    session.clear()


def get_current_admin(session) -> "Admin | None":
    """
    Retrieves the currently logged-in Admin from the database.

    Usage in a route:
        admin = get_current_admin(session)
        if admin is None:
            return redirect(url_for('admin.login'))

    Returns None if:
      - No admin is logged in (session key missing)
      - The admin ID in session doesn't match any DB record (e.g., deleted)
    """
    from models import Admin
    admin_id = session.get("admin_id")
    if not admin_id:
        return None
    return Admin.query.get(admin_id)


def is_admin_logged_in(session) -> bool:
    """Quick check — returns True if an admin session is active."""
    return bool(session.get("logged_in") and session.get("admin_id"))


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    """
    Only runs when you execute:  python app.py
    Does NOT run when Flask is imported (e.g., by run.py or gunicorn).

    debug=True enables:
      - Auto-reload on code changes
      - Interactive Werkzeug debugger in the browser on exceptions
      - Detailed error pages with tracebacks
    """
    flask_app = create_app(config_name="development")
    flask_app.run(debug=True, host="0.0.0.0", port=5000)
