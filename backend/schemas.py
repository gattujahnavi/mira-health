# schemas.py
"""
Pydantic models for request/response validation.
Handles all input validation: email format, date constraints, numeric ranges.
"""
from pydantic import BaseModel, EmailStr, field_validator, model_validator
from datetime import date
from typing import Optional


class PatientCreate(BaseModel):
    full_name:   str
    dob:         date
    email:       EmailStr
    glucose:     float
    haemoglobin: float
    cholesterol: float

    @field_validator("full_name")
    @classmethod
    def name_not_empty(cls, v):
        v = v.strip()
        if not v or len(v) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return v

    @field_validator("dob")
    @classmethod
    def dob_not_future(cls, v):
        """Date of birth cannot be in the future."""
        if v > date.today():
            raise ValueError("Date of birth cannot be a future date")
        # Reasonable age limit: 0–130 years
        age = (date.today() - v).days // 365
        if age > 130:
            raise ValueError("Please enter a valid date of birth")
        return v

    @field_validator("glucose")
    @classmethod
    def glucose_range(cls, v):
        if not (0 < v < 1000):
            raise ValueError("Glucose must be a positive number (mg/dL)")
        return round(v, 2)

    @field_validator("haemoglobin")
    @classmethod
    def haemoglobin_range(cls, v):
        if not (0 < v < 30):
            raise ValueError("Haemoglobin must be between 0 and 30 g/dL")
        return round(v, 2)

    @field_validator("cholesterol")
    @classmethod
    def cholesterol_range(cls, v):
        if not (0 < v < 1000):
            raise ValueError("Cholesterol must be a positive number (mg/dL)")
        return round(v, 2)


class PatientUpdate(BaseModel):
    full_name:   Optional[str]   = None
    dob:         Optional[date]  = None
    email:       Optional[EmailStr] = None
    glucose:     Optional[float] = None
    haemoglobin: Optional[float] = None
    cholesterol: Optional[float] = None

    @field_validator("dob")
    @classmethod
    def dob_not_future(cls, v):
        if v and v > date.today():
            raise ValueError("Date of birth cannot be a future date")
        return v

    @field_validator("glucose")
    @classmethod
    def glucose_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Glucose must be positive")
        return v

    @field_validator("haemoglobin")
    @classmethod
    def haemoglobin_positive(cls, v):
        if v is not None and (v <= 0 or v > 30):
            raise ValueError("Haemoglobin must be between 0 and 30")
        return v

    @field_validator("cholesterol")
    @classmethod
    def cholesterol_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Cholesterol must be positive")
        return v


class PatientResponse(BaseModel):
    id:          int
    full_name:   str
    dob:         date
    email:       str
    glucose:     float
    haemoglobin: float
    cholesterol: float
    remarks:     Optional[str] = None
    created_at:  Optional[str] = None
    updated_at:  Optional[str] = None

    model_config = {"from_attributes": True}
