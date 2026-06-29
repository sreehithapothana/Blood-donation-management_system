"""
models.py  (project root)
==========================
This file is the DOCUMENTATION / EXPLANATION layer for the backend setup.
The actual model classes live in  app/models.py  (the Flask app package),
which is the single source of truth for all SQLAlchemy table definitions.

This root-level file re-exports everything from app/models.py so that:
  - Scripts like seed.py and app.py can do:  from models import Admin
  - There is exactly ONE db instance and ONE MetaData object — no conflicts.

--------------------------------------------------------------------------------
FULL MODEL EXPLANATIONS
--------------------------------------------------------------------------------

MODEL 1 — Admin (NEW)
  Table: admins
  Purpose: System administrators who can log in to manage the platform.

  Key concepts demonstrated:
    a) Werkzeug Password Hashing
       - generate_password_hash("plain")  → "pbkdf2:sha256:260000$salt$hash"
       - check_password_hash(stored, "plain") → True / False
       - Passwords are NEVER stored as plain text.
       - Even if the database is stolen, plain-text passwords are safe.

    b) Flask Sessions (used in routes, not in the model itself)
       - After login: session["admin_id"] = admin.id
       - On every protected route: check session.get("admin_id")
       - On logout: session.clear()
       - Flask sessions are signed cookies — SECRET_KEY prevents tampering.

  Fields: id, username (unique), email (unique), password_hash,
          role, is_active, created_at, last_login

  Methods:
    .set_password(plain)    → hashes and stores password
    .check_password(plain)  → True if plain matches stored hash
    .record_login()         → updates last_login to now()

--------------------------------------------------------------------------------

MODEL 2 — Donor
  Table: donors
  Purpose: Registered blood donors.

  Relationships:
    One Donor → Many Donations   (via .donations dynamic relationship)

  Notable fields:
    blood_group  — CheckConstraint ensures only valid groups stored
    is_available — Boolean flag for donor status
    last_donated — Date of last donation (helps determine eligibility)

  Computed properties:
    .total_donations     → count of Donation records
    .total_units_donated → sum of Donation.units_donated
    .availability_label  → "Available" / "Not Available"
    .availability_badge  → Bootstrap CSS class

--------------------------------------------------------------------------------

MODEL 3 — BloodRequest
  Table: blood_requests
  Purpose: Blood requests submitted for patients in need.

  Status lifecycle:
    Pending → Fulfilled (via .mark_fulfilled())
    Pending → Cancelled (via .mark_cancelled())

  Urgency levels: Low | Medium | Critical
  Status values:  Pending | Fulfilled | Cancelled

  All values validated with db.CheckConstraint at the database level.

  Computed properties:
    .urgency_badge  → Bootstrap color class
    .urgency_icon   → Emoji (🟢/🟡/🔴)
    .status_badge   → Bootstrap color class

--------------------------------------------------------------------------------

MODEL 4 — BloodStock
  Table: blood_stock
  Purpose: Inventory — one row per blood group (8 rows total).

  Thresholds:
    0 units      → Out of Stock  (badge: dark)
    1–10 units   → Critical      (badge: danger)
    11–30 units  → Low           (badge: warning)
    31–60 units  → Moderate      (badge: info)
    60+ units    → Good          (badge: success)

  Methods:
    .add_units(n)    → safely adds n units
    .remove_units(n) → deducts n units; returns False if insufficient

--------------------------------------------------------------------------------

MODEL 5 — Donation
  Table: donations
  Purpose: Audit log of individual donation events.

  Foreign key: donor_id → donors.id  (with CASCADE on delete)
  One Donor can have many Donation records (one-to-many).

--------------------------------------------------------------------------------
"""

# Re-export everything from the app package so root-level scripts can import:
#   from models import Admin, Donor, BloodRequest, BloodStock, Donation, BLOOD_GROUPS
from app.models import (
    Admin,
    Donor,
    BloodRequest,
    BloodStock,
    Donation,
    BLOOD_GROUPS,
)

__all__ = [
    "Admin",
    "Donor",
    "BloodRequest",
    "BloodStock",
    "Donation",
    "BLOOD_GROUPS",
]
