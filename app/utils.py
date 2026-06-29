"""
app/utils.py — Reusable Route Decorators & Helpers
====================================================
Decorators defined here are imported by route files to protect views.

Python Decorator Pattern:
  A decorator is a function that wraps another function.
  @admin_required on a route means: before running the route, check the session.
  If the check fails → redirect. Otherwise → run the original route function.

Usage in routes:
    from app.utils import admin_required, donor_required

    @donors_bp.route("/sensitive")
    @admin_required       ← runs FIRST; redirects if not admin
    def sensitive_view():
        ...
"""

from functools import wraps
from flask import session, redirect, url_for, flash


# =============================================================================
# DECORATOR 1: @admin_required
# =============================================================================
def admin_required(f):
    """
    Protects a route so only logged-in admins can access it.

    How it works:
      1. Flask calls this wrapper instead of the original route function.
      2. It checks session['user_type'] == 'admin' and session['user_id'].
      3. If valid → call the original route function normally.
      4. If not → flash an error and redirect to the admin login page.

    Example:
        @admin_bp.route("/dashboard")
        @admin_required
        def admin_dashboard():
            return render_template("admin/dashboard.html")
    """
    @wraps(f)   # Preserves the original function's name and docstring
    def decorated_function(*args, **kwargs):
        if session.get("user_type") != "admin" or not session.get("user_id"):
            flash("Please log in as an administrator to access this page.", "warning")
            return redirect(url_for("auth.admin_login"))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# DECORATOR 2: @donor_required
# =============================================================================
def donor_required(f):
    """
    Protects a route so only logged-in donors can access it.

    Checks session['user_type'] == 'donor'.
    Redirects to donor login page if not authenticated.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_type") != "donor" or not session.get("user_id"):
            flash("Please log in to your donor account to access this page.", "warning")
            return redirect(url_for("auth.donor_login"))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# DECORATOR 3: @login_required (either admin OR donor)
# =============================================================================
def login_required(f):
    """
    Protects a route that requires ANY authenticated user (admin or donor).
    Redirects to the combined login page if no session is active.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.donor_login"))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# SESSION HELPERS
# =============================================================================
def set_admin_session(admin) -> None:
    """
    Writes admin identity into Flask session after successful login.
    Keys stored:
      user_id    → Admin.id (primary key)
      user_name  → Admin.username (for navbar display)
      user_type  → "admin" (used by @admin_required decorator)
    """
    session["user_id"]   = admin.id
    session["user_name"] = admin.username
    session["user_type"] = "admin"
    session["user_email"] = admin.email


def set_donor_session(donor) -> None:
    """
    Writes donor identity into Flask session after successful login.
    Keys stored:
      user_id    → Donor.id
      user_name  → Donor.name
      user_type  → "donor"
      user_email → Donor.email
      blood_group→ Donor.blood_group (shown in navbar)
    """
    session["user_id"]     = donor.id
    session["user_name"]   = donor.name
    session["user_type"]   = "donor"
    session["user_email"]  = donor.email
    session["blood_group"] = donor.blood_group


def clear_session() -> None:
    """
    Clears all session data on logout.
    session.clear() removes every key, effectively logging the user out.
    Flask then issues a cleared session cookie to the browser.
    """
    session.clear()


def get_session_info() -> dict:
    """
    Returns a dictionary with the current session state.
    Used by templates via context_processor (see app/__init__.py).
    """
    return {
        "is_logged_in":  bool(session.get("user_id")),
        "is_admin":      session.get("user_type") == "admin",
        "is_donor":      session.get("user_type") == "donor",
        "user_name":     session.get("user_name", ""),
        "user_id":       session.get("user_id"),
        "user_email":    session.get("user_email", ""),
        "blood_group":   session.get("blood_group", ""),
    }
