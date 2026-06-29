"""
seed.py — Populate the database with sample data for development/demo.
Run ONCE with: python seed.py
"""

from app import create_app, db
from app.models import Donor, BloodRequest, BloodStock, Donation
from datetime import date, datetime

app = create_app()

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

SAMPLE_DONORS = [
    {"name": "Ravi Kumar",    "email": "ravi.kumar@mail.com",   "phone": "9876543210", "blood_group": "O+",  "age": 28, "gender": "Male",   "city": "Delhi",   "is_available": True,  "last_donated": date(2024, 3, 15)},
    {"name": "Priya Sharma",  "email": "priya.s@mail.com",      "phone": "9988776655", "blood_group": "A-",  "age": 25, "gender": "Female", "city": "Mumbai",  "is_available": False, "last_donated": date(2024, 1, 10)},
    {"name": "Amit Patel",    "email": "amit.patel@mail.com",   "phone": "9123456789", "blood_group": "B+",  "age": 32, "gender": "Male",   "city": "Pune",    "is_available": True,  "last_donated": None},
    {"name": "Sunita Verma",  "email": "sunita.v@mail.com",     "phone": "9321654987", "blood_group": "AB+", "age": 27, "gender": "Female", "city": "Jaipur",  "is_available": True,  "last_donated": date(2024, 2, 20)},
    {"name": "Mohit Singh",   "email": "mohit.s@mail.com",      "phone": "9654321870", "blood_group": "O-",  "age": 35, "gender": "Male",   "city": "Delhi",   "is_available": True,  "last_donated": date(2023, 12, 5)},
    {"name": "Anjali Nair",   "email": "anjali.n@mail.com",     "phone": "9871234560", "blood_group": "B-",  "age": 22, "gender": "Female", "city": "Kochi",   "is_available": False, "last_donated": None},
    {"name": "Deepak Gupta",  "email": "deepak.g@mail.com",     "phone": "9543217890", "blood_group": "A+",  "age": 30, "gender": "Male",   "city": "Mumbai",  "is_available": True,  "last_donated": date(2024, 4, 1)},
    {"name": "Kavya Reddy",   "email": "kavya.r@mail.com",      "phone": "9432109876", "blood_group": "AB-", "age": 29, "gender": "Female", "city": "Hyderabad","is_available": True, "last_donated": None},
    {"name": "Suresh Babu",   "email": "suresh.b@mail.com",     "phone": "9012345678", "blood_group": "O+",  "age": 40, "gender": "Male",   "city": "Chennai", "is_available": True,  "last_donated": date(2024, 3, 28)},
    {"name": "Meera Joshi",   "email": "meera.j@mail.com",      "phone": "9765432109", "blood_group": "A+",  "age": 26, "gender": "Female", "city": "Pune",    "is_available": True,  "last_donated": None},
]

SAMPLE_REQUESTS = [
    {"patient_name": "Ramesh Yadav",   "blood_group": "AB-", "units_required": 2, "hospital_name": "AIIMS Delhi",       "hospital_city": "Delhi",     "contact_number": "9811223344", "urgency": "Critical", "requested_by": "Dr. Kapoor",   "notes": "Post surgery — urgent need."},
    {"patient_name": "Fatima Khan",    "blood_group": "O+",  "units_required": 1, "hospital_name": "Apollo Hospital",   "hospital_city": "Mumbai",    "contact_number": "9822334455", "urgency": "Medium",   "requested_by": "Relative",     "notes": None},
    {"patient_name": "Arjun Mehta",    "blood_group": "B+",  "units_required": 3, "hospital_name": "Fortis Hospital",   "hospital_city": "Pune",      "contact_number": "9833445566", "urgency": "Low",      "requested_by": "Arjun Mehta",  "notes": "Scheduled surgery next week."},
    {"patient_name": "Lakshmi Iyer",   "blood_group": "A-",  "units_required": 2, "hospital_name": "Manipal Hospital",  "hospital_city": "Bangalore", "contact_number": "9844556677", "urgency": "Critical", "requested_by": "Dr. Shankar",  "notes": "Accident victim."},
    {"patient_name": "Vivek Malhotra", "blood_group": "O-",  "units_required": 1, "hospital_name": "Max Hospital",      "hospital_city": "Delhi",     "contact_number": "9855667788", "urgency": "Medium",   "requested_by": "Vivek Malhotra","notes": None},
]

SAMPLE_STOCK = [
    ("A+",  75), ("A-",  40), ("B+",  60), ("B-",  20),
    ("O+",  85), ("O-",  30), ("AB+", 50), ("AB-",  5),
]


def seed():
    with app.app_context():
        print("Seeding database...")

        # Clear existing data
        Donation.query.delete()
        BloodRequest.query.delete()
        Donor.query.delete()
        BloodStock.query.delete()
        db.session.commit()

        # Seed Donors
        donors = []
        for data in SAMPLE_DONORS:
            donor = Donor(**data)
            db.session.add(donor)
            donors.append(donor)
        db.session.commit()
        print(f"   [OK] Added {len(donors)} donors")

        # Seed Donations
        donation_data = [
            (donors[0], 1, date(2024, 3, 15), "AIIMS Delhi"),
            (donors[0], 1, date(2023, 9, 10), "Safdarjung Hospital"),
            (donors[1], 1, date(2024, 1, 10), "Kokilaben Hospital"),
            (donors[2], 1, date(2024, 4, 1),  "Ruby Hall Clinic"),
            (donors[6], 2, date(2024, 4, 1),  "Lilavati Hospital"),
            (donors[8], 1, date(2024, 3, 28), "Apollo Chennai"),
        ]
        for donor, units, ddate, hospital in donation_data:
            d = Donation(donor_id=donor.id, units_donated=units,
                         donation_date=ddate, donated_to=hospital)
            db.session.add(d)
        db.session.commit()
        print(f"   [OK] Added {len(donation_data)} donation records")

        # Seed Blood Requests
        for i, req_data in enumerate(SAMPLE_REQUESTS):
            req = BloodRequest(**req_data)
            if i == 2:  # Mark one as Fulfilled
                req.status = "Fulfilled"
                req.fulfilled_on = datetime(2024, 4, 5)
            db.session.add(req)
        db.session.commit()
        print(f"   [OK] Added {len(SAMPLE_REQUESTS)} blood requests")

        # Seed Blood Stock
        for group, units in SAMPLE_STOCK:
            stock = BloodStock(blood_group=group, units_available=units)
            db.session.add(stock)
        db.session.commit()
        print(f"   [OK] Initialized blood stock for {len(SAMPLE_STOCK)} blood groups")

        print("\n   Database seeded successfully!")
        print("   Run: python run.py  ->  http://127.0.0.1:5000")


if __name__ == "__main__":
    seed()
