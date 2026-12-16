"""Tax Deadline Planner, One-Page PDF Reports, and User Profile/Privacy routes."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import cleanup_expired_uploads, get_current_user_id
from app.models.entities import AISRecord, Document, TaxCalculationHistory, User
from app.schemas.tax import ProfileUpdateSchema, ReportGenerateSchema
from app.services.ais_reconciler import reconcile_ais_records
from app.services.demo_data import SYNTHETIC_DEADLINES_FY_2026_27, ensure_demo_seed
from app.services.report_generator import generate_one_page_tax_summary_pdf
from app.tax_engine.calculator import TaxInput, calculate_tax_comparison

deadlines_router = APIRouter(prefix="/deadlines", tags=["deadlines"])
reports_router = APIRouter(prefix="/reports", tags=["reports"])
profile_router = APIRouter(prefix="/profile", tags=["profile"])


@deadlines_router.get("")
def get_deadlines(financial_year: str = "FY 2026-27"):
    return {
        "financial_year": financial_year,
        "deadlines": SYNTHETIC_DEADLINES_FY_2026_27,
    }


@reports_router.post("/one-page-pdf")
def download_one_page_report(
    payload: ReportGenerateSchema,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    comparison = calculate_tax_comparison(TaxInput(**payload.tax_input.model_dump()))
    ais_records = db.query(AISRecord).filter(AISRecord.user_id == user_id).all()
    ais_summary = reconcile_ais_records(ais_records)["summary"]
    pdf_bytes = generate_one_page_tax_summary_pdf(
        taxpayer_name=payload.taxpayer_name,
        comparison=comparison,
        ais_summary=ais_summary,
        is_demo=payload.is_demo,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="TaxSaathi_OnePage_Summary.pdf"'
        },
    )


@profile_router.get("")
def get_profile(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    doc_count = db.query(Document).filter(Document.user_id == user_id).count()
    ais_count = db.query(AISRecord).filter(AISRecord.user_id == user_id).count()
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "pan_masked": user.pan_masked,
            "employer_name": user.employer_name,
            "age_category": user.age_category,
            "employment_type": user.employment_type,
            "city_tier": user.city_tier,
            "financial_year": user.financial_year,
            "preferred_regime": user.preferred_regime,
            "is_demo": user.is_demo,
            "auto_delete_hours": user.auto_delete_hours,
        },
        "storage_stats": {
            "documents_count": doc_count,
            "ais_records_count": ais_count,
        },
    }


@profile_router.put("")
def update_profile(
    payload: ProfileUpdateSchema,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return {"updated": True, "user": {"id": user.id, "full_name": user.full_name, "city_tier": user.city_tier, "financial_year": user.financial_year, "preferred_regime": user.preferred_regime, "auto_delete_hours": user.auto_delete_hours}}


@profile_router.delete("/data")
def delete_all_user_data(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """Delete all uploaded documents, extracted data, AIS records, and calculation history."""
    docs = db.query(Document).filter(Document.user_id == user_id).all()
    deleted_files = 0
    for d in docs:
        if d.storage_path:
            p = Path(d.storage_path)
            if p.exists():
                p.unlink(missing_ok=True)
                deleted_files += 1
        db.delete(d)

    ais_deleted = db.query(AISRecord).filter(AISRecord.user_id == user_id).delete()
    hist_deleted = db.query(TaxCalculationHistory).filter(TaxCalculationHistory.user_id == user_id).delete()
    db.commit()
    return {
        "deleted_documents": len(docs),
        "deleted_files_from_disk": deleted_files,
        "deleted_ais_records": ais_deleted,
        "deleted_calculation_history": hist_deleted,
    }


@profile_router.post("/cleanup-expired")
def trigger_expired_cleanup(db: Session = Depends(get_db)):
    removed = cleanup_expired_uploads(db)
    return {"expired_documents_removed": removed}
