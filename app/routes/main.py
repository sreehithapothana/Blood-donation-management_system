from flask import Blueprint, render_template
from app.models import Donor, BloodRequest, BloodStock, Donation
from app import db

main_bp = Blueprint("main", __name__)


# -----------------------------------------------------------------------------
# Home / Landing Page
# -----------------------------------------------------------------------------
@main_bp.route("/")
def index():
    """
    Landing page showing system overview stats and quick actions.
    Fetches aggregate counts for the hero stats section.
    """
    total_donors = Donor.query.count()
    active_donors = Donor.query.filter_by(is_available=True).count()
    pending_requests = BloodRequest.query.filter_by(status="Pending").count()
    critical_requests = BloodRequest.query.filter_by(
        status="Pending", urgency="Critical"
    ).count()
    blood_stock = BloodStock.query.order_by(BloodStock.blood_group).all()

    return render_template(
        "index.html",
        total_donors=total_donors,
        active_donors=active_donors,
        pending_requests=pending_requests,
        critical_requests=critical_requests,
        blood_stock=blood_stock,
    )


# -----------------------------------------------------------------------------
# Dashboard
# -----------------------------------------------------------------------------
@main_bp.route("/dashboard")
def dashboard():
    """
    Dashboard page with statistics, blood stock overview, and recent activity.
    """
    total_donors = Donor.query.count()
    active_donors = Donor.query.filter_by(is_available=True).count()
    total_requests = BloodRequest.query.count()
    pending_requests = BloodRequest.query.filter_by(status="Pending").count()
    fulfilled_requests = BloodRequest.query.filter_by(status="Fulfilled").count()
    critical_requests = BloodRequest.query.filter_by(
        status="Pending", urgency="Critical"
    ).count()

    blood_stock = BloodStock.query.order_by(BloodStock.blood_group).all()

    recent_requests = (
        BloodRequest.query
        .order_by(BloodRequest.requested_on.desc())
        .limit(5)
        .all()
    )
    recent_donors = (
        Donor.query
        .order_by(Donor.registered_on.desc())
        .limit(5)
        .all()
    )
    recent_donations = (
        Donation.query
        .order_by(Donation.donation_date.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "dashboard.html",
        total_donors=total_donors,
        active_donors=active_donors,
        total_requests=total_requests,
        pending_requests=pending_requests,
        fulfilled_requests=fulfilled_requests,
        critical_requests=critical_requests,
        blood_stock=blood_stock,
        recent_requests=recent_requests,
        recent_donors=recent_donors,
        recent_donations=recent_donations,
    )


# -----------------------------------------------------------------------------
# Error Handlers
# -----------------------------------------------------------------------------
def page_not_found(e):
    return render_template("errors/404.html"), 404


def internal_error(e):
    db.session.rollback()
    return render_template("errors/500.html"), 500


# -----------------------------------------------------------------------------
# Static Pages
# -----------------------------------------------------------------------------
@main_bp.route("/about")
def about():
    return render_template("pages/about.html")

@main_bp.route("/faq")
def faq():
    return render_template("pages/faq.html")

@main_bp.route("/contact")
def contact():
    return render_template("pages/contact.html")

@main_bp.route("/privacy")
def privacy():
    return render_template("pages/privacy.html")

@main_bp.route("/terms")
def terms():
    return render_template("pages/terms.html")
