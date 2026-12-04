import os
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./superdoc.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DoctorProfile(Base):
    __tablename__ = "doctor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(160), nullable=False)
    email = Column(String(180), unique=True, nullable=False, index=True)
    nmr_id = Column(String(64), unique=True, nullable=True, index=True)
    hpr_id = Column(String(64), unique=True, nullable=True)
    specialty = Column(String(100), default="General / MBBS")
    nmr_verified = Column(Boolean, default=False)
    available_for_locum = Column(Boolean, default=False)
    cme_hours_annual = Column(Float, default=0.0)
    pubmed_count = Column(Integer, default=0)
    total_score = Column(Integer, default=0)
    tier = Column(String(40), default="Unverified")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    credentials = relationship("CredentialVault", back_populates="doctor", cascade="all, delete-orphan")
    procedures = relationship("ProcedureLog", back_populates="doctor", cascade="all, delete-orphan")
    alerts = relationship("MedAlert", back_populates="doctor", cascade="all, delete-orphan")


class CredentialVault(Base):
    __tablename__ = "credential_vault"

    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"), nullable=False, index=True)
    category = Column(String(50), nullable=False)  # emergency, compliance, academic, degree
    title = Column(String(140), nullable=False)
    issuer = Column(String(140), nullable=True)
    issued_on = Column(Date, nullable=True)
    expires_on = Column(Date, nullable=True)
    verified = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    doctor = relationship("DoctorProfile", back_populates="credentials")


class ProcedureLog(Base):
    __tablename__ = "procedure_logs"

    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"), nullable=False, index=True)
    procedure_name = Column(String(140), nullable=False)
    case_count = Column(Integer, default=1)
    qr_token = Column(String(64), unique=True, nullable=False)
    consultant_nmr = Column(String(64), nullable=True)
    qr_verified = Column(Boolean, default=False)
    logged_on = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    doctor = relationship("DoctorProfile", back_populates="procedures")


class MedAlert(Base):
    __tablename__ = "med_alerts"

    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id"), nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)  # expiry, gap_to_cme, bond_roi, locum
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    action_label = Column(String(80), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    doctor = relationship("DoctorProfile", back_populates="alerts")


class WaitlistSignup(Base):
    __tablename__ = "waitlist_signups"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(180), unique=True, nullable=False, index=True)
    reg_no = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
