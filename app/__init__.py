import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from config import config_options

# Initialize extensions (without app binding yet — Application Factory pattern)
db     = SQLAlchemy()
migrate = Migrate()
csrf    = CSRFProtect()


def create_app(config_name="default"):
    """
    Application Factory Function.
    Creates and configures the Flask application instance.
    """
    app = Flask(__name__, instance_relative_config=True)

    # Load configuration
    app.config.from_object(config_options[config_name])

    # Ensure the instance folder exists (where SQLite DB lives)
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Bind extensions to the app
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # -------------------------------------------------------------------------
    # Register Blueprints
    # -------------------------------------------------------------------------
    from app.routes.main     import main_bp
    from app.routes.donors   import donors_bp
    from app.routes.requests import requests_bp
    from app.routes.admin    import admin_bp
    from app.routes.auth     import auth_bp          # NEW: auth module

    app.register_blueprint(main_bp)
    app.register_blueprint(donors_bp,   url_prefix="/donors")
    app.register_blueprint(requests_bp, url_prefix="/requests")
    app.register_blueprint(admin_bp,    url_prefix="/admin")
    app.register_blueprint(auth_bp,     url_prefix="/auth")   # NEW

    # -------------------------------------------------------------------------
    # Context Processor — inject session info into EVERY template
    # -------------------------------------------------------------------------
    # context_processor makes returned dict available in all Jinja2 templates
    # WITHOUT passing it explicitly in render_template() calls.
    # Templates can use:  {{ current_user.user_name }}, {{ current_user.is_admin }}
    from app.utils import get_session_info

    @app.context_processor
    def inject_session_info():
        """
        Makes session info available globally in all templates as `current_user`.
        Example in template:
            {% if current_user.is_admin %}
                <a href="/admin">Admin Panel</a>
            {% endif %}
        """
        return {"current_user": get_session_info()}

    # -------------------------------------------------------------------------
    # Register Error Handlers
    # -------------------------------------------------------------------------
    from app.routes.main import page_not_found, internal_error
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(500, internal_error)

    # -------------------------------------------------------------------------
    # Initialize DB & Seed Default Data on First Run
    # -------------------------------------------------------------------------
    with app.app_context():
        _seed_initial_data(app)

    return app


def _seed_initial_data(app):
    """
    Creates all tables and seeds the default admin + blood stock rows.
    Safe to call on every startup — checks before inserting.
    """
    from app.models import Admin, BloodStock

    BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

    db.create_all()

    # Default admin account
    if Admin.query.count() == 0:
        admin = Admin(
            username=app.config.get("DEFAULT_ADMIN_USERNAME", "admin"),
            email=app.config.get("DEFAULT_ADMIN_EMAIL", "admin@bloodlink.com"),
            role="superadmin",
        )
        admin.set_password(app.config.get("DEFAULT_ADMIN_PASSWORD", "admin123"))
        db.session.add(admin)

    # One stock row per blood group
    for group in BLOOD_GROUPS:
        if not BloodStock.query.filter_by(blood_group=group).first():
            db.session.add(BloodStock(blood_group=group, units_available=0))

    db.session.commit()
