from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import BloodStock, Donor, BloodRequest, Donation
from datetime import datetime
import json

admin_bp = Blueprint("admin", __name__)

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]


def ensure_stock_rows():
    """
    Ensure all 8 blood group rows exist in the blood_stock table.
    Called at the start of admin routes that need stock data.
    """
    for group in BLOOD_GROUPS:
        existing = BloodStock.query.filter_by(blood_group=group).first()
        if not existing:
            db.session.add(BloodStock(blood_group=group, units_available=0))
    db.session.commit()


# -----------------------------------------------------------------------------
# ADMIN PANEL OVERVIEW  (GET)
# -----------------------------------------------------------------------------
@admin_bp.route("/")
def panel():
    """Professional Admin Dashboard with system metrics and Chart.js data."""
    ensure_stock_rows()

    # Cards Data
    total_donors = Donor.query.count()
    total_requests = BloodRequest.query.count()
    approved_requests = BloodRequest.query.filter_by(status="Approved").count()
    pending_requests = BloodRequest.query.filter_by(status="Pending").count()
    rejected_requests = BloodRequest.query.filter_by(status="Rejected").count()
    available_blood_units = db.session.query(db.func.sum(BloodStock.units_available)).scalar() or 0

    # Recent Activity Data Tables
    latest_donors = Donor.query.order_by(Donor.registered_on.desc()).all()
    latest_requests = BloodRequest.query.order_by(BloodRequest.requested_on.desc()).all()

    # Chart.js Data: Blood Stock
    blood_stock = BloodStock.query.order_by(BloodStock.blood_group).all()
    stock_labels = [s.blood_group for s in blood_stock]
    stock_data = [s.units_available for s in blood_stock]

    # Chart.js Data: Request Statuses
    req_labels = ["Pending", "Approved", "Rejected"]
    req_data = [pending_requests, approved_requests, rejected_requests]

    return render_template(
        "admin/panel.html",
        total_donors=total_donors,
        total_requests=total_requests,
        approved_requests=approved_requests,
        pending_requests=pending_requests,
        available_blood_units=available_blood_units,
        latest_donors=latest_donors,
        latest_requests=latest_requests,
        stock_labels_json=json.dumps(stock_labels),
        stock_data_json=json.dumps(stock_data),
        req_labels_json=json.dumps(req_labels),
        req_data_json=json.dumps(req_data),
    )


# -----------------------------------------------------------------------------
# BLOOD STOCK MANAGEMENT  (GET + POST)
# -----------------------------------------------------------------------------
@admin_bp.route("/stock", methods=["GET", "POST"])
def blood_stock():
    """
    View and update blood stock inventory.
    GET  → display all blood group stocks.
    POST → update units for a specific blood group (one group at a time).
    """
    ensure_stock_rows()

    if request.method == "POST":
        blood_group = request.form.get("blood_group")
        units_str = request.form.get("units_available", "0")

        try:
            units = int(units_str)
            if units < 0:
                raise ValueError
        except ValueError:
            flash("❌ Invalid unit value. Please enter a non-negative integer.", "danger")
            return redirect(url_for("admin.blood_stock"))

        stock = BloodStock.query.filter_by(blood_group=blood_group).first()
        if stock:
            stock.units_available = units
            stock.last_updated = datetime.utcnow()
            db.session.commit()
            flash(
                f"✅ Blood stock for {blood_group} updated to {units} units.",
                "success",
            )
        else:
            flash(f"❌ Blood group '{blood_group}' not found.", "danger")

        return redirect(url_for("admin.blood_stock"))

    stocks = BloodStock.query.order_by(BloodStock.blood_group).all()
    return render_template("admin/blood_stock.html", stocks=stocks)
