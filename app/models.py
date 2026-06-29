from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

# Valid blood groups — used in models (CheckConstraint) and forms (SelectField)
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]


# =============================================================================
# MODEL 0: Admin
# =============================================================================
class Admin(db.Model):
    """
    System administrator who can log in to manage the platform.
    Passwords are stored as PBKDF2-HMAC-SHA256 hashes via Werkzeug.
    Session stores admin_id after login.
    """
    __tablename__ = "admins"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(50),  unique=True, nullable=False, index=True)
    email         = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.String(20),  nullable=False, default="admin")
    is_active     = db.Column(db.Boolean,     default=True,   nullable=False)
    created_at    = db.Column(db.DateTime,    default=datetime.utcnow, nullable=False)
    last_login    = db.Column(db.DateTime,    nullable=True)

    def set_password(self, plain_text: str) -> None:
        """Hash and store password using PBKDF2-HMAC-SHA256."""
        self.password_hash = generate_password_hash(plain_text)

    def check_password(self, plain_text: str) -> bool:
        """Verify plain-text password against stored hash."""
        return check_password_hash(self.password_hash, plain_text)

    def record_login(self) -> None:
        """Call after successful login to update last_login timestamp."""
        self.last_login = datetime.utcnow()

    def __repr__(self) -> str:
        return f"<Admin {self.username} [{self.role}]>"


# =============================================================================
# MODEL 1: Donor
# =============================================================================
class Donor(db.Model):
    """
    Represents a blood donor registered in the system.
    Now includes password_hash for donor login authentication.
    One donor can have many Donation records (one-to-many relationship).
    """
    __tablename__ = "donors"

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone         = db.Column(db.String(15),  nullable=False)
    blood_group   = db.Column(db.String(5),   nullable=False, index=True)
    age           = db.Column(db.Integer,     nullable=False)
    gender        = db.Column(db.String(10),  nullable=False)
    address       = db.Column(db.Text,        nullable=True)
    city          = db.Column(db.String(50),  nullable=False, index=True)
    is_available  = db.Column(db.Boolean,     default=True,  nullable=False)
    last_donated  = db.Column(db.Date,        nullable=True)

    # ── Authentication fields (nullable so existing rows stay intact) ─────────
    # nullable=True because existing donors seeded without passwords still work.
    # Donors created via the /auth/register route will always have a hash set.
    password_hash = db.Column(db.String(255), nullable=True)

    # ── Timestamps ────────────────────────────────────────────────────────────
    registered_on = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow,
                              onupdate=datetime.utcnow, nullable=True)
    last_login    = db.Column(db.DateTime, nullable=True)

    # ── Relationship ──────────────────────────────────────────────────────────
    donations = db.relationship(
        "Donation",
        backref="donor",
        lazy="dynamic",
        cascade="all, delete-orphan"
    )

    # ── Password Methods ──────────────────────────────────────────────────────
    def set_password(self, plain_text: str) -> None:
        """Hash and store password. Called on registration and password reset."""
        self.password_hash = generate_password_hash(plain_text)

    def check_password(self, plain_text: str) -> bool:
        """Verify password during login. Returns False if no password set."""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, plain_text)

    def has_password(self) -> bool:
        """Returns True if this donor account has a password (can log in)."""
        return bool(self.password_hash)

    def record_login(self) -> None:
        """Updates last_login timestamp. Call after successful donor login."""
        self.last_login = datetime.utcnow()

    # ── Computed Properties ───────────────────────────────────────────────────
    def __repr__(self):
        return f"<Donor {self.name} [{self.blood_group}]>"

    @property
    def total_donations(self):
        """Returns the total number of donations this donor has made."""
        return self.donations.count()

    @property
    def availability_label(self):
        """Returns a human-readable availability string."""
        return "Available" if self.is_available else "Not Available"

    @property
    def availability_badge(self):
        """Returns Bootstrap badge class for availability."""
        return "success" if self.is_available else "danger"


# =============================================================================
# MODEL 2: BloodRequest
# =============================================================================
class BloodRequest(db.Model):
    """
    Represents a request for blood submitted by a patient or their representative.
    Tracks urgency, status, and hospital details.
    """
    __tablename__ = "blood_requests"

    # Status choices
    STATUS_PENDING = "Pending"
    STATUS_APPROVED = "Approved"
    STATUS_REJECTED = "Rejected"

    # Urgency choices
    URGENCY_LOW = "Low"
    URGENCY_MEDIUM = "Medium"
    URGENCY_CRITICAL = "Critical"

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units_required = db.Column(db.Integer, nullable=False)
    hospital_name = db.Column(db.String(150), nullable=False)
    hospital_city = db.Column(db.String(50), nullable=False)
    contact_number = db.Column(db.String(15), nullable=False)
    urgency = db.Column(db.String(10), nullable=False, default=URGENCY_MEDIUM)
    status = db.Column(db.String(15), nullable=False, default=STATUS_PENDING)
    requested_by = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    requested_on = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fulfilled_on = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"<BloodRequest {self.patient_name} [{self.blood_group}] - {self.status}>"

    @property
    def urgency_badge(self):
        """Returns Bootstrap badge class for urgency level."""
        mapping = {
            self.URGENCY_LOW: "success",
            self.URGENCY_MEDIUM: "warning",
            self.URGENCY_CRITICAL: "danger",
        }
        return mapping.get(self.urgency, "secondary")

    @property
    def urgency_icon(self):
        """Returns an emoji icon for urgency level."""
        mapping = {
            self.URGENCY_LOW: "🟢",
            self.URGENCY_MEDIUM: "🟡",
            self.URGENCY_CRITICAL: "🔴",
        }
        return mapping.get(self.urgency, "⚪")

    @property
    def status_badge(self):
        """Returns Bootstrap badge class for request status."""
        mapping = {
            self.STATUS_PENDING: "warning",
            self.STATUS_APPROVED: "success",
            self.STATUS_REJECTED: "danger",
        }
        return mapping.get(self.status, "secondary")


# =============================================================================
# MODEL 3: BloodStock
# =============================================================================
class BloodStock(db.Model):
    """
    Tracks the current inventory (units available) for each blood group.
    There is exactly ONE row per blood group (8 rows total).
    """
    __tablename__ = "blood_stock"

    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(5), unique=True, nullable=False)
    units_available = db.Column(db.Integer, default=0, nullable=False)
    last_updated = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    def __repr__(self):
        return f"<BloodStock {self.blood_group}: {self.units_available} units>"

    @property
    def stock_status(self):
        """Returns a text status based on current unit level."""
        if self.units_available == 0:
            return "Out of Stock"
        elif self.units_available <= 10:
            return "Critical"
        elif self.units_available <= 30:
            return "Low"
        elif self.units_available <= 60:
            return "Moderate"
        else:
            return "Good"

    @property
    def stock_badge(self):
        """Returns Bootstrap badge color class for stock status."""
        mapping = {
            "Out of Stock": "dark",
            "Critical": "danger",
            "Low": "warning",
            "Moderate": "info",
            "Good": "success",
        }
        return mapping.get(self.stock_status, "secondary")

    @property
    def stock_percentage(self):
        """Returns percentage (capped at 100) assuming 100 units = full stock."""
        return min(int((self.units_available / 100) * 100), 100)

    @property
    def progress_bar_class(self):
        """Returns Bootstrap progress bar class based on stock level."""
        pct = self.stock_percentage
        if pct <= 10:
            return "bg-danger"
        elif pct <= 30:
            return "bg-warning"
        elif pct <= 60:
            return "bg-info"
        else:
            return "bg-success"


# =============================================================================
# MODEL 4: Donation (History Log)
# =============================================================================
class Donation(db.Model):
    """
    Records a single donation event by a donor.
    Links back to the Donor model via foreign key.
    """
    __tablename__ = "donations"

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(
        db.Integer,
        db.ForeignKey("donors.id", ondelete="CASCADE"),
        nullable=False
    )
    units_donated = db.Column(db.Integer, default=1, nullable=False)
    donation_date = db.Column(db.Date, nullable=False, default=date.today)
    donated_to = db.Column(db.String(150), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<Donation by Donor#{self.donor_id} on {self.donation_date}>"
