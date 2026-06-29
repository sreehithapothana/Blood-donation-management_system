"""
app/routes/auth.py — Authentication Blueprint
===============================================
All routes related to:
  - Admin login / logout
  - Donor registration
  - Donor login / logout
  - Protected donor dashboard

SESSION DESIGN:
  After login, the session stores:
    session["user_id"]    → int  (Admin.id or Donor.id)
    session["user_type"]  → str  ("admin" or "donor")
    session["user_name"]  → str  (display name for navbar)
    session["user_email"] → str  (email)
    session["blood_group"]→ str  (only for donors, shown in navbar badge)

  On logout: session.clear() wipes all keys.

ROUTE MAP:
  GET  /auth/admin-login    → show admin login form
  POST /auth/admin-login    → validate credentials, set session, redirect dashboard
  GET  /auth/login          → show donor login form
  POST /auth/login          → validate credentials, set session, redirect dashboard
  GET  /auth/register       → show donor registration form
  POST /auth/register       → create donor account, auto-login, redirect dashboard
  GET  /auth/donor-dashboard → donor's personal dashboard (protected)
  POST /auth/logout         → clear session, redirect home
"""

from datetime import datetime
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    session,
    request,
)
from app import db
from app.models import Admin, Donor, BloodRequest, Donation
from app.forms import AdminLoginForm, DonorLoginForm, DonorRegisterForm
from app.utils import (
    set_admin_session,
    set_donor_session,
    clear_session,
    admin_required,
    donor_required,
)

auth_bp = Blueprint("auth", __name__)


# =============================================================================
# ROUTE 1: Admin Login  (GET + POST)
# =============================================================================
@auth_bp.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    """
    GET  → Renders the admin login form (auth/admin_login.html).
    POST → Validates credentials:
            1. Find Admin by username.
            2. Call admin.check_password(form.password.data).
            3. If valid: call set_admin_session(), record login, redirect to admin panel.
            4. If invalid: flash error, re-render form (do NOT reveal which field was wrong).

    Security note:
      - We use a generic "Invalid credentials" message whether the username
        or password is wrong. This prevents username enumeration attacks.
    """
    # Already logged in as admin? Skip the form.
    if session.get("user_type") == "admin":
        return redirect(url_for("admin.panel"))

    form = AdminLoginForm()

    if form.validate_on_submit():
        # Step 1: Fetch admin by username (case-insensitive)
        admin = Admin.query.filter_by(
            username=form.username.data.strip().lower()
        ).first()

        # Step 2: Verify password hash
        if admin and admin.is_active and admin.check_password(form.password.data):
            # Step 3a: Set session and update last_login timestamp
            set_admin_session(admin)
            admin.record_login()
            db.session.commit()

            flash(f"Welcome back, {admin.username}! You are logged in as Admin.", "success")

            # Step 4: Redirect to intended page (next param) or admin panel
            next_page = request.args.get("next")
            return redirect(next_page or url_for("admin.panel"))

        # Step 3b: Invalid credentials — generic message
        flash("Invalid username or password. Please try again.", "danger")

    return render_template("auth/admin_login.html", form=form, title="Admin Login")


# =============================================================================
# ROUTE 2: Donor Login  (GET + POST)
# =============================================================================
@auth_bp.route("/login", methods=["GET", "POST"])
def donor_login():
    """
    GET  → Renders the donor login form (auth/login.html).
    POST → Validates donor email + password:
            1. Find Donor by email (lowercased for case-insensitivity).
            2. Check donor.has_password() → donor must have registered via the portal.
            3. Call donor.check_password(plaintext).
            4. If valid: set_donor_session(), record_login(), redirect to donor dashboard.
            5. If invalid: flash generic error.

    Note: Donors seeded via seed.py (without passwords) cannot log in here.
          They must use /auth/register to create a portal account.
    """
    # Already logged in? Redirect appropriately.
    if session.get("user_type") == "donor":
        return redirect(url_for("auth.donor_dashboard"))
    if session.get("user_type") == "admin":
        return redirect(url_for("admin.panel"))

    form = DonorLoginForm()

    if form.validate_on_submit():
        donor = Donor.query.filter_by(
            email=form.email.data.strip().lower()
        ).first()

        if donor and donor.has_password() and donor.check_password(form.password.data):
            set_donor_session(donor)
            donor.record_login()
            db.session.commit()

            flash(f"Welcome back, {donor.name}! You are logged in.", "success")

            next_page = request.args.get("next")
            return redirect(next_page or url_for("auth.donor_dashboard"))

        # Generic error — never say "wrong password" vs "email not found"
        flash("Invalid email or password. If you haven't registered yet, please sign up.", "danger")

    return render_template("auth/login.html", form=form, title="Donor Login")


# =============================================================================
# ROUTE 3: Donor Registration  (GET + POST)
# =============================================================================
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """
    GET  → Renders the registration form (auth/register.html).
    POST → Processes new donor account creation:
            1. Validate form (including validate_email() custom validator).
            2. Create Donor object with all profile fields.
            3. Call donor.set_password() to hash and store the password.
            4. Save to DB.
            5. Auto-login (set session) — no need to log in separately.
            6. Flash success and redirect to donor dashboard.

    If validation fails → re-render form with error highlights (Bootstrap is-invalid).

    IMPORTANT:
      - Passwords are hashed via Werkzeug before being stored.
      - Email is always lowercased before saving.
      - The validate_email() method in DonorRegisterForm queries DB for uniqueness.
    """
    # Already logged in?
    if session.get("user_id"):
        return redirect(url_for("auth.donor_dashboard"))

    form = DonorRegisterForm()

    if form.validate_on_submit():
        # Create new donor — all fields from form
        donor = Donor(
            name=form.name.data.strip(),
            email=form.email.data.strip().lower(),
            phone=form.phone.data.strip(),
            age=form.age.data,
            gender=form.gender.data,
            blood_group=form.blood_group.data,
            city=form.city.data.strip(),
            address=form.address.data.strip() if form.address.data else None,
            is_available=True,
        )

        # Hash and store password (NEVER store plain text)
        donor.set_password(form.password.data)

        db.session.add(donor)
        db.session.commit()

        # Auto-login after registration — better UX
        set_donor_session(donor)

        flash(
            f"Account created successfully! Welcome to BloodLink, {donor.name}.",
            "success",
        )
        return redirect(url_for("auth.donor_dashboard"))

    return render_template("auth/register.html", form=form, title="Create Donor Account")


# =============================================================================
# ROUTE 4: Donor Dashboard  (GET — Protected)
# =============================================================================
@auth_bp.route("/donor-dashboard")
@donor_required   # ← decorator checks session; redirects to login if not donor
def donor_dashboard():
    """
    Protected donor personal area.
    Only accessible to logged-in donors (enforced by @donor_required).

    Fetches:
      - The current donor from DB (using session["user_id"])
      - Their donation history (ordered by date descending)
      - Their blood requests if any (where requested_by == donor name)
      - Summary stats for their profile card
    """
    donor_id = session["user_id"]
    donor = Donor.query.get_or_404(donor_id)

    donations = (
        Donation.query
        .filter_by(donor_id=donor_id)
        .order_by(Donation.donation_date.desc())
        .limit(10)
        .all()
    )

    # Requests submitted by this donor (matched by name — simple approach)
    my_requests = (
        BloodRequest.query
        .filter_by(requested_by=donor.name)
        .order_by(BloodRequest.requested_on.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "auth/donor_dashboard.html",
        donor=donor,
        donations=donations,
        my_requests=my_requests,
        title=f"{donor.name} — My Dashboard",
    )


# =============================================================================
# ROUTE 5: Logout  (POST — accepts GET for convenience)
# =============================================================================
@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    """
    Logs out the current user (admin or donor).

    Steps:
      1. Read user_type from session for the goodbye message.
      2. Call clear_session() → session.clear() wipes all keys.
      3. Flash a goodbye message.
      4. Redirect to home page.

    Why POST is preferred for logout:
      - GET logout links can be triggered by browser prefetch, bots, or
        malicious <img src="/logout"> tags (CSRF via URL).
      - Using POST + CSRF token prevents this.
      - We also accept GET here for simplicity in links.
    """
    user_name = session.get("user_name", "User")
    user_type = session.get("user_type", "")

    clear_session()

    if user_type == "admin":
        flash(f"You have been logged out of the Admin Panel, {user_name}.", "info")
    else:
        flash(f"You have been logged out, {user_name}. See you soon!", "info")

    return redirect(url_for("main.index"))
