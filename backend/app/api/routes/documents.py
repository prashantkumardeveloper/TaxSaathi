"""Document upload, extraction review, manual correction, and deletion endpoints."""

from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    cleanup_expired_uploads,
    get_current_user_id,
    store_upload_securely,
    validate_upload_file,
)
from app.extraction.pipeline import process_uploaded_document
from app.extraction.validators import validate_extracted_fields
from app.models.entities import Document, User
from app.schemas.tax import DocumentCorrectionSchema
from app.services.demo_data import ensure_demo_seed

router = APIRouter(prefix="/documents", tags=["documents"])


def _serialize_doc(doc: Document) -> dict:
    return {
        "id": doc.id,
        "filename": doc.filename,
        "document_type": doc.document_type,
        "file_hash": doc.file_hash,
        "file_size_bytes": doc.file_size_bytes,
        "extraction_method": doc.extraction_method,
        "status": doc.status,
        "overall_confidence": doc.overall_confidence,
        "raw_text_preview": doc.raw_text_preview,
        "extracted_fields": doc.extracted_fields or {},
        "field_confidences": doc.field_confidences or {},
        "missing_fields": doc.missing_fields or [],
        "validation_issues": doc.validation_issues or [],
        "is_duplicate": doc.is_duplicate,
        "is_synthetic_demo": doc.is_synthetic_demo,
        "created_at": doc.created_at.isoformat() if doc.created_at else None,
        "expires_at": doc.expires_at.isoformat() if doc.expires_at else None,
    }


@router.get("")
def list_documents(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    cleanup_expired_uploads(db)
    docs = (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .order_by(Document.created_at.desc())
        .all()
    )
    return {"documents": [_serialize_doc(d) for d in docs]}


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(default="form16"),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if user_id == "demo-user":
        ensure_demo_seed(db)
    if document_type not in {"form16", "payslip"}:
        raise HTTPException(status_code=400, detail="document_type must be 'form16' or 'payslip'.")

    content = await file.read()
    ext = validate_upload_file(file, content)
    storage_path = store_upload_securely(content, ext)

    user = db.query(User).filter(User.id == user_id).first()
    auto_hours = user.auto_delete_hours if user else 24

    doc = process_uploaded_document(
        db=db,
        user_id=user_id,
        filename=file.filename or f"uploaded{ext}",
        doc_type=document_type,
        file_bytes=content,
        storage_path=storage_path,
        auto_delete_hours=auto_hours,
    )
    return {"document": _serialize_doc(doc)}


@router.put("/{doc_id}/review")
def review_and_correct_document(
    doc_id: str,
    payload: DocumentCorrectionSchema,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == user_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    merged_fields = {**(doc.extracted_fields or {}), **payload.extracted_fields}
    updated_conf = {**(doc.field_confidences or {})}
    for k in payload.extracted_fields:
        updated_conf[k] = 1.0  # User-verified value

    missing, issues, overall = validate_extracted_fields(
        fields=merged_fields,
        confidences=updated_conf,
        doc_type=doc.document_type,
    )
    doc.extracted_fields = merged_fields
    doc.field_confidences = updated_conf
    doc.missing_fields = missing
    doc.validation_issues = issues
    doc.overall_confidence = overall
    doc.status = payload.status
    db.commit()
    db.refresh(doc)
    return {"document": _serialize_doc(doc)}


@router.delete("/{doc_id}")
def delete_document(
    doc_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == user_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if doc.storage_path:
        Path(doc.storage_path).unlink(missing_ok=True)
    db.delete(doc)
    db.commit()
    return {"deleted": True, "id": doc_id}
