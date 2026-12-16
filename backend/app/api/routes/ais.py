"""AIS Import and Reconciliation API routes."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.entities import AISRecord
from app.schemas.tax import AISRecordCreateSchema
from app.services.ais_reconciler import parse_imported_ais_file, reconcile_ais_records
from app.services.demo_data import ensure_demo_seed

router = APIRouter(prefix="/ais", tags=["ais"])


@router.get("")
def get_ais_reconciliation(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    records = (
        db.query(AISRecord)
        .filter(AISRecord.user_id == user_id)
        .order_by(AISRecord.created_at.desc())
        .all()
    )
    return reconcile_ais_records(records)


@router.post("/records", status_code=status.HTTP_201_CREATED)
def add_ais_record(
    payload: AISRecordCreateSchema,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    record = AISRecord(
        user_id=user_id,
        financial_year=payload.financial_year,
        source_category=payload.source_category,
        payer_name=payload.payer_name,
        reported_amount=payload.reported_amount,
        user_declared_amount=payload.user_declared_amount,
        tds_reported=payload.tds_reported,
        tds_claimed=payload.tds_claimed,
        is_synthetic_demo=False,
    )
    db.add(record)
    db.commit()
    records = db.query(AISRecord).filter(AISRecord.user_id == user_id).all()
    return reconcile_ais_records(records)


@router.post("/import")
async def import_ais_file(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    raw = await file.read()
    try:
        parsed_rows = parse_imported_ais_file(file.filename or "ais.json", raw)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse AIS import: {exc}")

    for row in parsed_rows:
        db.add(
            AISRecord(
                user_id=user_id,
                financial_year=row["financial_year"],
                source_category=row["source_category"],
                payer_name=row["payer_name"],
                reported_amount=row["reported_amount"],
                user_declared_amount=row["user_declared_amount"],
                tds_reported=row["tds_reported"],
                tds_claimed=row["tds_claimed"],
                is_synthetic_demo=False,
            )
        )
    db.commit()
    records = db.query(AISRecord).filter(AISRecord.user_id == user_id).all()
    return reconcile_ais_records(records)


@router.delete("/records/{record_id}")
def delete_ais_record(
    record_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    rec = db.query(AISRecord).filter(AISRecord.id == record_id, AISRecord.user_id == user_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="AIS record not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True, "id": record_id}
