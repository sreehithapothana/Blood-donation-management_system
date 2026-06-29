import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'instance', 'blood_donation.db')
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('ALTER TABLE donors ADD COLUMN password_hash VARCHAR(255)')
    conn.commit()
    conn.close()
    print("Successfully added password_hash column.")
except Exception as e:
    print(f"Error: {e}")
