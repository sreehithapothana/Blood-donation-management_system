from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import Donor, Donation
from app.forms import DonorForm, DonationForm
from datetime import datetime

donors_bp = Blueprint("donors", __name__)


# -----------------------------------------------------------------------------
# LIST all donors  (GET)
# -----------------------------------------------------------------------------
@donors_bp.route("/")
def list_donors():
    """
    Display all donors with optional filtering by blood group, city, availability.
    Supports GET query params: blood_group, city, available, search
    """
    query = Donor.query

    blood_group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()
    available = request.args.get("available", "").strip()
    search = request.args.get("search", "").strip()

    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter(Donor.city.ilike(f"%{city}%"))
    if available == "yes":
        query = query.filter_by(is_available=True)
    elif available == "no":
        query = query.filter_by(is_available=False)
    if search:
        query = query.filter(Donor.name.ilike(f"%{search}%"))

    donors = query.order_by(Donor.registered_on.desc()).all()

    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

    return render_template(
        "donors/list.html",
        donors=donors,
        blood_groups=blood_groups,
        selected_group=blood_group,
        selected_city=city,
        selected_available=available,
        search=search,
    )


# -----------------------------------------------------------------------------
# ADD new donor  (GET = show form, POST = handle submission)
# -----------------------------------------------------------------------------
@donors_bp.route("/add", methods=["GET", "POST"])
def add_donor():
    """Add a new donor using WTForms with CSRF protection."""
    form = DonorForm()
    if form.validate_on_submit():
        donor = Donor(
            name=form.name.data,
            email=form.email.data.lower(),
            phone=form.phone.data,
            blood_group=form.blood_group.data,
            age=form.age.data,
            gender=form.gender.data,
            address=form.address.data,
            city=form.city.data,
            is_available=form.is_available.data,
            last_donated=form.last_donated.data,
        )
        db.session.add(donor)
        db.session.commit()
        flash(f"✅ Donor '{donor.name}' registered successfully!", "success")
        return redirect(url_for("donors.list_donors"))

    return render_template("donors/add.html", form=form, title="Register New Donor")


# -----------------------------------------------------------------------------
# VIEW single donor profile  (GET)
# -----------------------------------------------------------------------------
@donors_bp.route("/<int:donor_id>")
def view_donor(donor_id):
    """Display a single donor's profile and their donation history."""
    donor = Donor.query.get_or_404(donor_id)
    donations = (
        Donation.query
        .filter_by(donor_id=donor_id)
        .order_by(Donation.donation_date.desc())
        .all()
    )
    donation_form = DonationForm()
    return render_template(
        "donors/detail.html",
        donor=donor,
        donations=donations,
        donation_form=donation_form,
    )


# -----------------------------------------------------------------------------
# EDIT donor  (GET = pre-filled form, POST = update)
# -----------------------------------------------------------------------------
@donors_bp.route("/<int:donor_id>/edit", methods=["GET", "POST"])
def edit_donor(donor_id):
    """Edit an existing donor's details."""
    donor = Donor.query.get_or_404(donor_id)
    form = DonorForm(obj=donor)

    if form.validate_on_submit():
        donor.name = form.name.data
        donor.email = form.email.data.lower()
        donor.phone = form.phone.data
        donor.blood_group = form.blood_group.data
        donor.age = form.age.data
        donor.gender = form.gender.data
        donor.address = form.address.data
        donor.city = form.city.data
        donor.is_available = form.is_available.data
        donor.last_donated = form.last_donated.data
        db.session.commit()
        flash(f"✅ Donor '{donor.name}' updated successfully!", "success")
        return redirect(url_for("donors.view_donor", donor_id=donor.id))

    return render_template(
        "donors/edit.html",
        form=form,
        donor=donor,
        title=f"Edit — {donor.name}",
    )


# -----------------------------------------------------------------------------
# DELETE donor  (POST only — form with CSRF token)
# -----------------------------------------------------------------------------
@donors_bp.route("/<int:donor_id>/delete", methods=["POST"])
def delete_donor(donor_id):
    """Delete a donor and all their donation records (CASCADE)."""
    donor = Donor.query.get_or_404(donor_id)
    name = donor.name
    db.session.delete(donor)
    db.session.commit()
    flash(f"🗑️ Donor '{name}' has been deleted.", "warning")
    return redirect(url_for("donors.list_donors"))


# -----------------------------------------------------------------------------
# TOGGLE availability  (POST)
# -----------------------------------------------------------------------------
@donors_bp.route("/<int:donor_id>/toggle", methods=["POST"])
def toggle_availability(donor_id):
    """Toggle a donor's availability status between available and not available."""
    donor = Donor.query.get_or_404(donor_id)
    donor.is_available = not donor.is_available
    db.session.commit()
    status = "available" if donor.is_available else "unavailable"
    flash(f"🔄 {donor.name} marked as {status}.", "info")
    return redirect(url_for("donors.list_donors"))


# -----------------------------------------------------------------------------
# LOG a new donation for a donor  (POST)
# -----------------------------------------------------------------------------
@donors_bp.route("/<int:donor_id>/donate", methods=["POST"])
def log_donation(donor_id):
    """Log a donation event for a specific donor and update last_donated date."""
    donor = Donor.query.get_or_404(donor_id)
    form = DonationForm()
    if form.validate_on_submit():
        donation = Donation(
            donor_id=donor_id,
            units_donated=form.units_donated.data,
            donation_date=form.donation_date.data,
            donated_to=form.donated_to.data,
            notes=form.notes.data,
        )
        donor.last_donated = form.donation_date.data
        db.session.add(donation)
        db.session.commit()
        flash("✅ Donation logged successfully!", "success")
    else:
        flash("❌ Failed to log donation. Please check the form.", "danger")
    return redirect(url_for("donors.view_donor", donor_id=donor_id))
