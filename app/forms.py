from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    IntegerField,
    SelectField,
    TextAreaField,
    BooleanField,
    DateField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)


# Shared blood group choices
BLOOD_GROUP_CHOICES = [
    ("", "-- Select Blood Group --"),
    ("A+", "A+"), ("A-", "A-"),
    ("B+", "B+"), ("B-", "B-"),
    ("O+", "O+"), ("O-", "O-"),
    ("AB+", "AB+"), ("AB-", "AB-"),
]


# =============================================================================
# FORM 1: DonorForm
# =============================================================================
class DonorForm(FlaskForm):
    """Form for registering or editing a blood donor."""

    name = StringField(
        "Full Name",
        validators=[DataRequired(message="Name is required."), Length(min=2, max=100)],
        render_kw={"placeholder": "e.g. Ravi Kumar"},
    )
    email = StringField(
        "Email Address",
        validators=[
            DataRequired(message="Email is required."),
            Email(message="Enter a valid email address."),
            Length(max=120),
        ],
        render_kw={"placeholder": "e.g. ravi@example.com"},
    )
    phone = StringField(
        "Phone Number",
        validators=[DataRequired(message="Phone number is required."), Length(min=7, max=15)],
        render_kw={"placeholder": "e.g. 9876543210"},
    )
    blood_group = SelectField(
        "Blood Group",
        choices=BLOOD_GROUP_CHOICES,
        validators=[DataRequired(message="Please select a blood group.")],
    )
    age = IntegerField(
        "Age",
        validators=[
            DataRequired(message="Age is required."),
            NumberRange(min=18, max=65, message="Age must be between 18 and 65."),
        ],
        render_kw={"placeholder": "e.g. 28"},
    )
    gender = SelectField(
        "Gender",
        choices=[
            ("", "-- Select Gender --"),
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other"),
        ],
        validators=[DataRequired(message="Please select a gender.")],
    )
    city = StringField(
        "City",
        validators=[DataRequired(message="City is required."), Length(max=50)],
        render_kw={"placeholder": "e.g. Delhi"},
    )
    address = TextAreaField(
        "Full Address",
        validators=[Optional(), Length(max=300)],
        render_kw={"rows": 3, "placeholder": "Street, Area, Landmark..."},
    )
    is_available = BooleanField("Available to Donate?", default=True)
    last_donated = DateField(
        "Last Donated On",
        validators=[Optional()],
        format="%Y-%m-%d",
    )
    submit = SubmitField("💾 Save Donor")


# =============================================================================
# FORM 2: BloodRequestForm
# =============================================================================
class BloodRequestForm(FlaskForm):
    """Form for submitting or editing a blood request."""

    patient_name = StringField(
        "Patient Name",
        validators=[DataRequired(message="Patient name is required."), Length(min=2, max=100)],
        render_kw={"placeholder": "e.g. Sunita Verma"},
    )
    blood_group = SelectField(
        "Required Blood Group",
        choices=BLOOD_GROUP_CHOICES,
        validators=[DataRequired(message="Please select a blood group.")],
    )
    units_required = IntegerField(
        "Units Required",
        validators=[
            DataRequired(message="Please specify required units."),
            NumberRange(min=1, max=20, message="Units must be between 1 and 20."),
        ],
        render_kw={"placeholder": "e.g. 2"},
    )
    hospital_name = StringField(
        "Hospital Name",
        validators=[DataRequired(message="Hospital name is required."), Length(max=150)],
        render_kw={"placeholder": "e.g. AIIMS Delhi"},
    )
    hospital_city = StringField(
        "Hospital City",
        validators=[DataRequired(message="Hospital city is required."), Length(max=50)],
        render_kw={"placeholder": "e.g. Delhi"},
    )
    contact_number = StringField(
        "Contact Number",
        validators=[DataRequired(message="Contact number is required."), Length(min=7, max=15)],
        render_kw={"placeholder": "e.g. 9876543210"},
    )
    urgency = SelectField(
        "Urgency Level",
        choices=[
            ("", "-- Select Urgency --"),
            ("Low", "🟢 Low"),
            ("Medium", "🟡 Medium"),
            ("Critical", "🔴 Critical"),
        ],
        validators=[DataRequired(message="Please select urgency level.")],
    )
    requested_by = StringField(
        "Requested By",
        validators=[DataRequired(message="Requester name is required."), Length(max=100)],
        render_kw={"placeholder": "e.g. Dr. Mehta or Patient's relative"},
    )
    notes = TextAreaField(
        "Additional Notes",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 3, "placeholder": "Any special requirements or medical notes..."},
    )
    submit = SubmitField("🩸 Submit Request")


# =============================================================================
# FORM 3: DonationForm
# =============================================================================
class DonationForm(FlaskForm):
    """Form to log a donation event for a donor (used on donor detail page)."""

    units_donated = IntegerField(
        "Units Donated",
        validators=[
            DataRequired(message="Units is required."),
            NumberRange(min=1, max=4, message="Units must be between 1 and 4."),
        ],
        render_kw={"placeholder": "e.g. 1"},
    )
    donation_date = DateField(
        "Donation Date",
        validators=[DataRequired(message="Date is required.")],
        format="%Y-%m-%d",
    )
    donated_to = StringField(
        "Donated To (Hospital / Recipient)",
        validators=[Optional(), Length(max=150)],
        render_kw={"placeholder": "e.g. Apollo Hospital, Mumbai"},
    )
    notes = TextAreaField(
        "Notes",
        validators=[Optional(), Length(max=300)],
        render_kw={"rows": 2, "placeholder": "Optional medical notes..."},
    )
    submit = SubmitField("Log Donation")


# =============================================================================
# FORM 4: AdminLoginForm
# =============================================================================
class AdminLoginForm(FlaskForm):
    """Login form for system administrators. Uses username + password."""

    username = StringField(
        "Username",
        validators=[DataRequired(message="Username is required."), Length(min=2, max=50)],
        render_kw={"placeholder": "Enter admin username", "autofocus": True},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
        render_kw={"placeholder": "Enter password"},
    )
    submit = SubmitField("Login to Admin Panel")


# =============================================================================
# FORM 5: DonorLoginForm
# =============================================================================
class DonorLoginForm(FlaskForm):
    """Login form for registered donors. Uses email + password."""

    email = StringField(
        "Email Address",
        validators=[
            DataRequired(message="Email is required."),
            Email(message="Enter a valid email address."),
        ],
        render_kw={"placeholder": "your@email.com", "autofocus": True},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
        render_kw={"placeholder": "Enter your password"},
    )
    submit = SubmitField("Login to Donor Portal")


# =============================================================================
# FORM 6: DonorRegisterForm
# =============================================================================
class DonorRegisterForm(FlaskForm):
    """
    Registration form for new donors who want to create an account.
    Includes all profile fields PLUS password setup.
    validate_email() is a custom WTForms validator that checks DB uniqueness.
    """

    # ── Personal ──────────────────────────────────────────────────────────────
    name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={"placeholder": "e.g. Ravi Kumar"},
    )
    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=120)],
        render_kw={"placeholder": "e.g. ravi@example.com"},
    )
    phone = StringField(
        "Phone Number",
        validators=[DataRequired(), Length(min=7, max=15)],
        render_kw={"placeholder": "e.g. 9876543210"},
    )
    age = IntegerField(
        "Age",
        validators=[DataRequired(), NumberRange(min=18, max=65, message="Age must be 18–65.")],
        render_kw={"placeholder": "e.g. 28"},
    )
    gender = SelectField(
        "Gender",
        choices=[("", "-- Select --"), ("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        validators=[DataRequired()],
    )

    # ── Blood ──────────────────────────────────────────────────────────────────
    blood_group = SelectField(
        "Blood Group",
        choices=BLOOD_GROUP_CHOICES,
        validators=[DataRequired()],
    )

    # ── Location ──────────────────────────────────────────────────────────────
    city = StringField(
        "City",
        validators=[DataRequired(), Length(max=50)],
        render_kw={"placeholder": "e.g. Delhi"},
    )
    address = TextAreaField(
        "Address (Optional)",
        validators=[Optional(), Length(max=300)],
        render_kw={"rows": 2, "placeholder": "Street, Area..."},
    )

    # ── Password ───────────────────────────────────────────────────────────────
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required."),
            Length(min=6, max=100, message="Password must be at least 6 characters."),
        ],
        render_kw={"placeholder": "Min. 6 characters"},
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Please confirm your password."),
            EqualTo("password", message="Passwords must match."),
        ],
        render_kw={"placeholder": "Re-enter password"},
    )

    submit = SubmitField("Create Donor Account")

    # ── Custom Validator: unique email ─────────────────────────────────────────
    def validate_email(self, field):
        """
        WTForms custom field validator (naming convention: validate_<fieldname>).
        Automatically called by form.validate_on_submit().
        Queries DB to ensure the email is not already registered.
        """
        from app.models import Donor
        existing = Donor.query.filter_by(email=field.data.lower()).first()
        if existing:
            raise ValidationError("This email is already registered. Please log in.")
