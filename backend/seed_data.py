"""
seed_data.py — Populate the database with sample patient records for demo/testing.
Run: python seed_data.py
"""
import requests
import json

BASE = "http://localhost:8000/api"

SAMPLE_PATIENTS = [
    {
        "full_name": "Priya Sharma",
        "dob": "1985-03-15",
        "email": "priya.sharma@example.com",
        "glucose": 98.5,
        "haemoglobin": 13.8,
        "cholesterol": 185.0,
    },
    {
        "full_name": "Rajesh Kumar",
        "dob": "1970-07-22",
        "email": "rajesh.kumar@example.com",
        "glucose": 132.0,
        "haemoglobin": 12.1,
        "cholesterol": 248.0,
    },
    {
        "full_name": "Ananya Patel",
        "dob": "1995-11-08",
        "email": "ananya.patel@example.com",
        "glucose": 105.0,
        "haemoglobin": 11.4,
        "cholesterol": 210.0,
    },
    {
        "full_name": "Mohammed Ali",
        "dob": "1960-01-30",
        "email": "mohammed.ali@example.com",
        "glucose": 158.0,
        "haemoglobin": 10.8,
        "cholesterol": 265.0,
    },
]

for p in SAMPLE_PATIENTS:
    r = requests.post(f"{BASE}/patients", json=p)
    if r.status_code == 201:
        data = r.json()
        print(f"✓ Added: {p['full_name']} (ID: {data['id']}) — Risk: {data['remarks'][:30]}...")
    elif r.status_code == 409:
        print(f"⚠ Already exists: {p['full_name']}")
    else:
        print(f"✗ Failed: {p['full_name']} — {r.text}")

print("\n✅ Seeding complete. Visit http://localhost:8000")
