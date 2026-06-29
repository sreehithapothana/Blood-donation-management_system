from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import BloodRequest
from app.forms import BloodRequestForm
from datetime import datetime

requests_bp = Blueprint("requests", __name__)


# -----------------------------------------------------------------------------
# LIST all blood requests  (GET)
# -----------------------------------------------------------------------------
@requests_bp.route("/")
def list_requests():
    """
    Display all blood requests with optional filters.
    Query params: blood_group, status, urgency, search
    """
    query = BloodRequest.query

    blood_group = request.args.get("blood_group", "").strip()
    status = request.args.get("status", "").strip()
    urgency = request.args.get("urgency", "").strip()
    search = request.args.get("search", "").strip()

    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if status:
        query = query.filter_by(status=status)
    if urgency:
        query = query.filter_by(urgency=urgency)
    if search:
        query = query.filter(
            BloodRequest.patient_name.ilike(f"%{search}%") |
            BloodRequest.hospital_name.ilike(f"%{search}%")
        )

    blood_requests = query.order_by(BloodRequest.requested_on.desc()).all()
    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

    return render_template(
        "requests/list.html",
        blood_requests=blood_requests,
        blood_groups=blood_groups,
        selected_group=blood_group,
        selected_status=status,
        selected_urgency=urgency,
        search=search,
    )


# -----------------------------------------------------------------------------
# ADD new blood request  (GET + POST)
# -----------------------------------------------------------------------------
@requests_bp.route("/add", methods=["GET", "POST"])
def add_request():
    """Submit a new blood request form."""
    form = BloodRequestForm()
    if form.validate_on_submit():
        blood_request = BloodRequest(
            patient_name=form.patient_name.data,
            blood_group=form.blood_group.data,
            units_required=form.units_required.data,
            hospital_name=form.hospital_name.data,
            hospital_city=form.hospital_city.data,
            contact_number=form.contact_number.data,
            urgency=form.urgency.data,
            requested_by=form.requested_by.data,
            notes=form.notes.data,
        )
        db.session.add(blood_request)
        db.session.commit()
        flash(
            f"✅ Blood request for '{blood_request.patient_name}' submitted successfully!",
            "success",
        )
        return redirect(url_for("requests.list_requests"))

    return render_template("requests/add.html", form=form, title="New Blood Request")


# -----------------------------------------------------------------------------
# VIEW single request  (GET)
# -----------------------------------------------------------------------------
@requests_bp.route("/<int:request_id>")
def view_request(request_id):
    """Display full detail of a single blood request."""
    blood_request = BloodRequest.query.get_or_404(request_id)
    return render_template("requests/detail.html", blood_request=blood_request)


# -----------------------------------------------------------------------------
# EDIT request  (GET + POST)
# -----------------------------------------------------------------------------
@requests_bp.route("/<int:request_id>/edit", methods=["GET", "POST"])
def edit_request(request_id):
    """Edit an existing blood request."""
    blood_request = BloodRequest.query.get_or_404(request_id)
    form = BloodRequestForm(obj=blood_request)

    if form.validate_on_submit():
        blood_request.patient_name = form.patient_name.data
        blood_request.blood_group = form.blood_group.data
        blood_request.units_required = form.units_required.data
        blood_request.hospital_name = form.hospital_name.data
        blood_request.hospital_city = form.hospital_city.data
        blood_request.contact_number = form.contact_number.data
        blood_request.urgency = form.urgency.data
        blood_request.requested_by = form.requested_by.data
        blood_request.notes = form.notes.data
        db.session.commit()
        flash("✅ Blood request updated successfully!", "success")
        return redirect(url_for("requests.view_request", request_id=blood_request.id))

    return render_template(
        "requests/edit.html",
        form=form,
        blood_request=blood_request,
        title=f"Edit Request — {blood_request.patient_name}",
    )


# -----------------------------------------------------------------------------
# UPDATE STATUS  (POST)
# -----------------------------------------------------------------------------
@requests_bp.route("/<int:request_id>/status", methods=["POST"])
def update_status(request_id):
    """
    Update the status of a blood request (Pending → Fulfilled / Cancelled).
    Called from the request detail page using a POST form button.
    """
    blood_request = BloodRequest.query.get_or_404(request_id)
    new_status = request.form.get("status")

    if new_status in [
        BloodRequest.STATUS_PENDING,
        BloodRequest.STATUS_APPROVED,
        BloodRequest.STATUS_REJECTED,
    ]:
        blood_request.status = new_status
        if new_status == BloodRequest.STATUS_APPROVED:
            blood_request.fulfilled_on = datetime.utcnow()
        db.session.commit()
        flash(f"🔄 Request status updated to '{new_status}'.", "info")
    else:
        flash("❌ Invalid status value.", "danger")

    return redirect(url_for("requests.view_request", request_id=request_id))


# -----------------------------------------------------------------------------
# DELETE request  (POST)
# -----------------------------------------------------------------------------
@requests_bp.route("/<int:request_id>/delete", methods=["POST"])
def delete_request(request_id):
    """Delete a blood request record."""
    blood_request = BloodRequest.query.get_or_404(request_id)
    name = blood_request.patient_name
    db.session.delete(blood_request)
    db.session.commit()
    flash(f"🗑️ Blood request for '{name}' has been deleted.", "warning")
    return redirect(url_for("requests.list_requests"))
