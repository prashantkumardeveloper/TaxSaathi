"""Health, developer info, and demo overview endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.developer import DEVELOPER_INFO
from app.extraction.ocr import is_tesseract_available
from app.services.demo_data import SYNTHETIC_DEMO_TAX_PROFILE, ensure_demo_seed
from app.tax_engine.calculator import TaxInput, calculate_tax_comparison
from app.tax_engine.tds import project_monthly_tds

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.app_env,
        "ai_provider": settings.ai_provider,
        "ocr_tesseract_available": is_tesseract_available(),
        "database_backend": "postgresql" if "postgresql" in settings.database_url else "sqlite",
    }


@router.get("/developer")
def get_developer_info():
    return DEVELOPER_INFO


@router.get("/demo/dashboard")
def get_demo_dashboard(db: Session = Depends(get_db)):
    ensure_demo_seed(db)
    tax_input = TaxInput(**SYNTHETIC_DEMO_TAX_PROFILE)
    comparison = calculate_tax_comparison(tax_input)
    best_regime = comparison["recommended_regime"]
    best_tax = comparison[f"{best_regime}_regime"]["total_tax_liability"]
    tds_proj = project_monthly_tds(
        annual_tax_liability=best_tax,
        tds_deducted_ytd=tax_input.tds_already_paid,
        months_completed=9,
    )
    return {
        "is_synthetic_demo": True,
        "demo_label": "SYNTHETIC DEMO DATA — Aarav Sharma (Sample Salaried Employee)",
        "profile": SYNTHETIC_DEMO_TAX_PROFILE,
        "comparison": comparison,
        "tds_projection": tds_proj,
    }
