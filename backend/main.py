# main.py
"""
MIRA — Medical Intelligence Robotic Automation
FastAPI backend with full CRUD + AI health prediction.

Endpoints:
  GET    /api/patients          - List all patients
  POST   /api/patients          - Create patient + generate AI remarks
  GET    /api/patients/{id}     - Get single patient
  PUT    /api/patients/{id}     - Update patient (regenerates AI remarks)
  DELETE /api/patients/{id}     - Delete patient
  POST   /api/patients/{id}/regenerate - Regenerate AI remarks for a patient
"""
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import date
import os

from database import get_db, init_db, Patient
from schemas import PatientCreate, PatientUpdate, PatientResponse
from ai_service import generate_health_prediction

# ── App Setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="MIRA — Health Prediction API",
    description="Medical Intelligence: patient blood test management with AI health predictions.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files and templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

app.mount("/static", StaticFiles(directory=os.path.join(FRONTEND_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(FRONTEND_DIR, "templates"))


@app.on_event("startup")
def startup():
    init_db()


# ── Frontend Route ─────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
def serve_frontend(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ── Helper: calculate age ──────────────────────────────────────────────────────
def calc_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


# ── CRUD Endpoints ─────────────────────────────────────────────────────────────

@app.get("/api/patients", response_model=list[PatientResponse])
def list_patients(db: Session = Depends(get_db)):
    """Return all patients ordered by most recently added."""
    patients = db.query(Patient).order_by(Patient.id.desc()).all()
    return [_to_response(p) for p in patients]


@app.post("/api/patients", response_model=PatientResponse, status_code=201)
def create_patient(data: PatientCreate, db: Session = Depends(get_db)):
    """
    Create a new patient record.
    Automatically calls Gemini AI to generate health prediction remarks.
    """
    # Check email uniqueness
    existing = db.query(Patient).filter(Patient.email == data.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="A patient with this email already exists")

    # Generate AI health prediction
    age = calc_age(data.dob)
    remarks = generate_health_prediction(
        full_name=data.full_name,
        age=age,
        glucose=data.glucose,
        haemoglobin=data.haemoglobin,
        cholesterol=data.cholesterol,
    )

    patient = Patient(
        full_name=data.full_name,
        dob=data.dob,
        email=data.email.lower(),
        glucose=data.glucose,
        haemoglobin=data.haemoglobin,
        cholesterol=data.cholesterol,
        remarks=remarks,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return _to_response(patient)


@app.get("/api/patients/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    """Get a single patient by ID."""
    patient = _get_or_404(patient_id, db)
    return _to_response(patient)


@app.put("/api/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: int, data: PatientUpdate, db: Session = Depends(get_db)):
    """
    Update patient details.
    Regenerates AI health prediction if any blood test value changed.
    """
    patient = _get_or_404(patient_id, db)

    # Track if blood values changed (triggers AI re-generation)
    blood_changed = any([
        data.glucose is not None and data.glucose != patient.glucose,
        data.haemoglobin is not None and data.haemoglobin != patient.haemoglobin,
        data.cholesterol is not None and data.cholesterol != patient.cholesterol,
    ])

    # Apply updates
    if data.full_name is not None:
        patient.full_name = data.full_name.strip()
    if data.dob is not None:
        patient.dob = data.dob
    if data.email is not None:
        # Check email uniqueness (exclude current patient)
        clash = db.query(Patient).filter(
            Patient.email == data.email.lower(),
            Patient.id != patient_id
        ).first()
        if clash:
            raise HTTPException(status_code=409, detail="Email already in use by another patient")
        patient.email = data.email.lower()
    if data.glucose is not None:
        patient.glucose = data.glucose
    if data.haemoglobin is not None:
        patient.haemoglobin = data.haemoglobin
    if data.cholesterol is not None:
        patient.cholesterol = data.cholesterol

    # Regenerate AI remarks if blood values changed
    if blood_changed:
        age = calc_age(patient.dob)
        patient.remarks = generate_health_prediction(
            full_name=patient.full_name,
            age=age,
            glucose=patient.glucose,
            haemoglobin=patient.haemoglobin,
            cholesterol=patient.cholesterol,
        )

    db.commit()
    db.refresh(patient)
    return _to_response(patient)


@app.delete("/api/patients/{patient_id}", status_code=204)
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    """Permanently delete a patient record."""
    patient = _get_or_404(patient_id, db)
    db.delete(patient)
    db.commit()


@app.post("/api/patients/{patient_id}/regenerate", response_model=PatientResponse)
def regenerate_remarks(patient_id: int, db: Session = Depends(get_db)):
    """Re-run AI prediction for an existing patient."""
    patient = _get_or_404(patient_id, db)
    age = calc_age(patient.dob)
    patient.remarks = generate_health_prediction(
        full_name=patient.full_name,
        age=age,
        glucose=patient.glucose,
        haemoglobin=patient.haemoglobin,
        cholesterol=patient.cholesterol,
    )
    db.commit()
    db.refresh(patient)
    return _to_response(patient)


# ── Helpers ───────────────────────────────────────────────────────────────────
def _get_or_404(patient_id: int, db: Session) -> Patient:
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p:
        raise HTTPException(status_code=404, detail=f"Patient #{patient_id} not found")
    return p


def _to_response(p: Patient) -> dict:
    return {
        "id": p.id,
        "full_name": p.full_name,
        "dob": p.dob,
        "email": p.email,
        "glucose": p.glucose,
        "haemoglobin": p.haemoglobin,
        "cholesterol": p.cholesterol,
        "remarks": p.remarks,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "updated_at": p.updated_at.isoformat() if p.updated_at else None,
    }
