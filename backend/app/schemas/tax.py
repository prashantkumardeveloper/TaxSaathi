"""Pydantic request and response schemas for TaxSaathi API."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class AuthRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    city_tier: str = "metro"
    age_category: str = "below_60"


class AuthLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TaxInputSchema(BaseModel):
    financial_year: str = "FY 2026-27"
    age_category: str = "below_60"
    city_type: str = "metro"
    employment_type: str = "salaried"
    is_govt_employee: bool = False
    basic_salary: float = Field(default=0.0, ge=0)
    da: float = Field(default=0.0, ge=0)
    hra_received: float = Field(default=0.0, ge=0)
    special_allowance: float = Field(default=0.0, ge=0)
    bonus_and_variable: float = Field(default=0.0, ge=0)
    perquisites: float = Field(default=0.0, ge=0)
    professional_tax: float = Field(default=0.0, ge=0)
    savings_interest: float = Field(default=0.0, ge=0)
    fd_and_other_interest: float = Field(default=0.0, ge=0)
    dividend_income: float = Field(default=0.0, ge=0)
    freelance_gross_receipts: float = Field(default=0.0, ge=0)
    freelance_presumptive_44ada: bool = True
    freelance_cash_receipts_pct: float = Field(default=0.0, ge=0, le=100)
    freelance_declared_profit_pct: float = Field(default=50.0, ge=0, le=100)
    freelance_actual_expenses: float = Field(default=0.0, ge=0)
    stcg_111a_gains: float = Field(default=0.0, ge=0)
    ltcg_112a_gains: float = Field(default=0.0, ge=0)
    rent_paid: float = Field(default=0.0, ge=0)
    lta_exemption: float = Field(default=0.0, ge=0)
    section_80c: float = Field(default=0.0, ge=0)
    section_80ccd1b_nps: float = Field(default=0.0, ge=0)
    section_80ccd2_employer_nps: float = Field(default=0.0, ge=0)
    section_80d_self: float = Field(default=0.0, ge=0)
    section_80d_parents: float = Field(default=0.0, ge=0)
    parents_senior_citizen: bool = False
    section_24b_home_loan_interest: float = Field(default=0.0, ge=0)
    other_chapter_via_deductions: float = Field(default=0.0, ge=0)
    tds_already_paid: float = Field(default=0.0, ge=0)
    advance_tax_paid: float = Field(default=0.0, ge=0)


class HRARequestSchema(BaseModel):
    basic_salary: float = Field(ge=0)
    da: float = Field(default=0.0, ge=0)
    hra_received: float = Field(ge=0)
    actual_rent_paid: float = Field(ge=0)
    city_type: str = "metro"


class WhatIfSimulationSchema(BaseModel):
    base_input: TaxInputSchema
    extra_80c: float = Field(default=0.0, ge=0)
    extra_80d: float = Field(default=0.0, ge=0)
    extra_nps_80ccd1b: float = Field(default=0.0, ge=0)
    extra_employer_nps_80ccd2: float = Field(default=0.0, ge=0)
    extra_home_loan_24b: float = Field(default=0.0, ge=0)
    extra_rent_paid: float = Field(default=0.0, ge=0)


class TDSProjectionSchema(BaseModel):
    annual_tax_liability: float = Field(ge=0)
    tds_deducted_ytd: float = Field(ge=0)
    months_completed: int = Field(default=9, ge=0, le=12)
    monthly_tds_history: Optional[List[float]] = None


class DocumentCorrectionSchema(BaseModel):
    extracted_fields: Dict[str, Any]
    status: str = "reviewed"


class AISRecordCreateSchema(BaseModel):
    financial_year: str = "FY 2026-27"
    source_category: str = Field(min_length=2, max_length=64)
    payer_name: str = Field(min_length=2, max_length=255)
    reported_amount: float = Field(ge=0)
    user_declared_amount: float = Field(ge=0)
    tds_reported: float = Field(default=0.0, ge=0)
    tds_claimed: float = Field(default=0.0, ge=0)


class ProfileUpdateSchema(BaseModel):
    full_name: Optional[str] = None
    employer_name: Optional[str] = None
    pan_masked: Optional[str] = None
    age_category: Optional[str] = None
    employment_type: Optional[str] = None
    city_tier: Optional[str] = None
    financial_year: Optional[str] = None
    preferred_regime: Optional[str] = None
    auto_delete_hours: Optional[int] = Field(default=None, ge=1, le=720)


class ReportGenerateSchema(BaseModel):
    taxpayer_name: str = "Aarav Sharma (Synthetic Demo)"
    tax_input: TaxInputSchema
    is_demo: bool = True
