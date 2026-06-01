# database.py
"""
Database setup using SQLAlchemy with SQLite (portable, no server needed).
Can be switched to PostgreSQL by changing DATABASE_URL in .env
"""
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.sql import func
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mira_health.db")

# SQLite needs special connect args for multithreading
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Patient(Base):
    """
    Patient table: stores blood test data and AI-generated health remarks.
    """
    __tablename__ = "patients"

    id          = Column(Integer, primary_key=True, index=True, autoincrement=True)
    full_name   = Column(String(200), nullable=False)
    dob         = Column(Date, nullable=False)             # date of birth
    email       = Column(String(200), nullable=False, unique=True, index=True)
    glucose     = Column(Float, nullable=False)            # mg/dL
    haemoglobin = Column(Float, nullable=False)            # g/dL
    cholesterol = Column(Float, nullable=False)            # mg/dL
    remarks     = Column(Text, nullable=True)              # AI-generated health prediction
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())


def get_db():
    """FastAPI dependency: yields DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables on app startup."""
    Base.metadata.create_all(bind=engine)
