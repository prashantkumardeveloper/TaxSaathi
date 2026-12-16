"""SQLAlchemy ORM models for TaxSaathi."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, default=_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    pan_masked = Column(String(16), default="ABCDE****F")
    employer_name = Column(String(255), default="")
    age_category = Column(String(32), default="below_60")  # below_60 | senior_60_79 | super_senior_80_plus
    employment_type = Column(String(32), default="salaried")  # salaried | freelancer | both
    city_tier = Column(String(16), default="metro")  # metro | non_metro
    financial_year = Column(String(16), default="FY 2026-27")
    preferred_regime = Column(String(16), default="new")
    is_demo = Column(Boolean, default=False)
    auto_delete_hours = Column(Integer, default=24)
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    ais_records = relationship("AISRecord", back_populates="user", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(64), primary_key=True, default=_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    document_type = Column(String(32), nullable=False)  # form16 | payslip | ais
    file_hash = Column(String(64), nullable=False, index=True)
    file_size_bytes = Column(Integer, nullable=False)
    storage_path = Column(String(512), nullable=False)
    extraction_method = Column(String(32), default="pdfplumber")  # pdfplumber | ocr | ai_assisted | demo
    status = Column(String(32), default="extracted")  # extracted | reviewed | error
    overall_confidence = Column(Float, default=0.0)
    raw_text_preview = Column(Text, default="")
    extracted_fields = Column(JSON, default=dict)
    field_confidences = Column(JSON, default=dict)
    missing_fields = Column(JSON, default=list)
    validation_issues = Column(JSON, default=list)
    is_duplicate = Column(Boolean, default=False)
    is_synthetic_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    expires_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="documents")


class AISRecord(Base):
    __tablename__ = "ais_records"

    id = Column(String(64), primary_key=True, default=_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    financial_year = Column(String(16), default="FY 2026-27")
    source_category = Column(String(64), nullable=False)  # Salary | Savings Interest | FD Interest | Dividend | Freelance 194J | SFT
    payer_name = Column(String(255), nullable=False)
    reported_amount = Column(Float, default=0.0)
    user_declared_amount = Column(Float, default=0.0)
    tds_reported = Column(Float, default=0.0)
    tds_claimed = Column(Float, default=0.0)
    is_synthetic_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    user = relationship("User", back_populates="ais_records")


class TaxCalculationHistory(Base):
    __tablename__ = "tax_calculation_history"

    id = Column(String(64), primary_key=True, default=_uuid)
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    financial_year = Column(String(16), nullable=False)
    input_payload = Column(JSON, nullable=False)
    result_payload = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
