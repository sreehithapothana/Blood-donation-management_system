# BloodLink — Blood Donation Management System

BloodLink is a comprehensive, modern, and production-ready healthcare management web application built with Flask, SQLAlchemy, and Bootstrap 5. It facilitates the registration of blood donors, manages blood inventory, and tracks blood requests from patients and hospitals.

## Features
- **Admin Dashboard:** Real-time analytics, Chart.js integrations, and full CRUD over donors, requests, and inventory.
- **Donor Portal:** Secure registration, login, and donation history tracking.
- **Blood Requests:** Hospitals and patients can request blood and track the status (Pending, Approved, Rejected).
- **Modern UI/UX:** Features a beautiful Glassmorphism design, Dark Mode toggle, Toast notifications, and sleek loading overlays.
- **Secure:** Password hashing (Werkzeug), robust Session management, and CSRF-protected forms.

---

## Complete Folder Structure

```text
blood_donation_system/
│
├── app/
│   ├── __init__.py          # Application factory & extensions setup
│   ├── models.py            # SQLAlchemy Database Models (Donor, Admin, BloodStock, BloodRequest, Donation)
│   ├── utils.py             # Helper utilities (auth required decorators, context processors)
│   ├── forms.py             # Flask-WTF forms for validation and CSRF protection
│   │
│   ├── routes/              # Blueprint Modules
│   │   ├── __init__.py
│   │   ├── admin.py         # Admin Dashboard and inventory logic
│   │   ├── auth.py          # Registration, Login, Logout logic
│   │   ├── donors.py        # Donor directory and CRUD
│   │   ├── main.py          # Landing page and static pages (FAQ, Contact, Privacy)
│   │   └── requests.py      # Blood request submission and management
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css    # Global CSS (Dark mode variables, animations, overrides)
│   │   ├── img/             # Static images (Hero, avatars, drops)
│   │   └── js/
│   │       └── main.js      # Global Javascript (currently lightweight)
│   │
│   └── templates/           # Jinja2 HTML Templates
│       ├── base.html        # Global layout (Navbar, Footer, Toasts, Loader)
│       ├── admin_base.html  # Admin-specific layout (Sidebar, Topbar)
│       ├── admin/           # Admin views (panel.html, blood_stock.html)
│       ├── auth/            # Auth views (login.html, register.html, dashboard.html)
│       ├── donors/          # Donor views (list.html, detail.html, add.html, edit.html)
│       ├── requests/        # Request views (list.html, add.html, detail.html, edit.html)
│       ├── pages/           # Static pages (faq.html, contact.html, privacy.html)
│       ├── errors/          # 404.html, 500.html
│       └── dashboard.html   # Main public dashboard
│
├── instance/
│   └── blood_bank.db        # SQLite Database (auto-generated)
│
├── run.py                   # Main entry point to run the application
├── requirements.txt         # Python dependencies
└── README.md                # Project documentation
```

---

## How to Run the Project

1. **Clone or Extract the Project**
   Ensure you are in the project root directory (`blood_donation_system/`).

2. **Set up a Virtual Environment (Recommended)**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   Make sure you have Flask, SQLAlchemy, and Flask-WTF installed.
   ```bash
   pip install Flask Flask-SQLAlchemy Flask-WTF Werkzeug
   ```

4. **Initialize the Database**
   Since the app uses SQLAlchemy, the database will be created automatically the first time you run it. However, to manually initialize or reset the database via the Flask Shell, run:
   ```bash
   python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
   ```
   *(Note: The application automatically inserts the 8 blood group rows into the `BloodStock` table the first time an admin accesses the stock panel).*

5. **Run the Development Server**
   ```bash
   python run.py
   ```
   The application will be accessible at `http://127.0.0.1:5000/`.

---

## Sample Admin Login

To access the Professional Admin Dashboard (`/admin`), use the following hardcoded secure credentials configured in `app/routes/auth.py`:

- **Admin Username:** `admin`
- **Admin Password:** `admin123`

Navigate to `http://127.0.0.1:5000/login`, select "Admin" as the user type, and enter these credentials to unlock the dashboard.

---

## Future Improvements

While this project is fully functional, here are areas for future expansion:
1. **Email Notifications:** Integrate `Flask-Mail` to send automated emails to donors when a critical blood request matching their blood group is approved.
2. **Geocoding & Maps:** Integrate Google Maps or Mapbox API on the "View Donors" page to show donors on an interactive map relative to the hospital's location.
3. **Database Migration:** Upgrade from SQLite to PostgreSQL for better scalability, and use `Flask-Migrate` (Alembic) to handle schema changes gracefully.
4. **Admin Management:** Move Admin credentials out of hardcoded logic and into a secure `AdminUser` database table, allowing for multiple admin accounts with varying role permissions.
5. **REST API:** Expose a secure JSON API (`/api/v1/stock`) to allow external hospital software systems to check inventory programmatically.

---

## Deployment (Render)

This project is fully configured for deployment on free hosting platforms like [Render](https://render.com/). 
1. The `Procfile` at the root specifies `web: gunicorn "app:create_app()"` which tells Render how to start the app.
2. The `requirements.txt` includes `gunicorn` and all required dependencies.
3. To deploy:
   - Push this code to a GitHub repository.
   - Create a new "Web Service" on Render and link the GitHub repository.
   - Set the Build Command to `pip install -r requirements.txt`.
   - Set the Start Command to `gunicorn "app:create_app()"`.
