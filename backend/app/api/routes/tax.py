"""Deterministic Tax Calculation, HRA, TDS, What-if Simulator, and Rules API routes."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.entities import TaxCalculationHistory
from app.schemas.tax import (
    HRARequestSchema,
    TDSProjectionSchema,
    TaxInputSchema,
    WhatIfSimulationSchema,
)
from app.tax_engine.calculator import TaxInput, calculate_tax_comparison
from app.tax_engine.hra import calculate_hra_exemption
from app.tax_engine.registry import get_rules, list_supported_years
from app.tax_engine.simulator import generate_optimization_suggestions, run_what_if_simulation
from app.tax_engine.tds import project_monthly_tds

router = APIRouter(prefix="/tax", tags=["tax"])


@router.get("/rules")
def get_tax_rules(financial_year: str = "FY 2026-27"):
    try:
        rules = get_rules(financial_year)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {
        "supported_years": list_supported_years(),
        "rules": asdict(rules),
    }


@router.post("/calculate")
def calculate_tax(
    payload: TaxInputSchema,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    try:
        tax_input = TaxInput(**payload.model_dump())
        result = calculate_tax_comparison(tax_input)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    try:
        history = TaxCalculationHistory(
            user_id=user_id,
            financial_year=payload.financial_year,
            input_payload=payload.model_dump(),
            result_payload={
                "recommended_regime": result["recommended_regime"],
                "new_tax": result["new_regime"]["total_tax_liability"],
                "old_tax": result["old_regime"]["total_tax_liability"],
                "tax_savings": result["tax_savings"],
            },
        )
        db.add(history)
        db.commit()
    except Exception:
        db.rollback()

    return result


@router.post("/hra")
def compute_hra(payload: HRARequestSchema):
    res = calculate_hra_exemption(
        basic_salary=payload.basic_salary,
        da=payload.da,
        hra_received=payload.hra_received,
        actual_rent_paid=payload.actual_rent_paid,
        city_type=payload.city_type,
    )
    return asdict(res)


@router.post("/simulate")
def simulate_what_if(payload: WhatIfSimulationSchema):
    base = TaxInput(**payload.base_input.model_dump())
    sim = run_what_if_simulation(
        base_input=base,
        extra_80c=payload.extra_80c,
        extra_80d=payload.extra_80d,
        extra_nps_80ccd1b=payload.extra_nps_80ccd1b,
        extra_employer_nps_80ccd2=payload.extra_employer_nps_80ccd2,
        extra_home_loan_24b=payload.extra_home_loan_24b,
        extra_rent_paid=payload.extra_rent_paid,
    )
    suggestions = generate_optimization_suggestions(base)
    return {**sim, "suggestions": suggestions}


@router.post("/tds-projection")
def compute_tds_projection(payload: TDSProjectionSchema):
    return project_monthly_tds(
        annual_tax_liability=payload.annual_tax_liability,
        tds_deducted_ytd=payload.tds_deducted_ytd,
        months_completed=payload.months_completed,
        monthly_tds_history=payload.monthly_tds_history,
    )
