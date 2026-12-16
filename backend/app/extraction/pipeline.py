"""End-to-end document extraction pipeline:
PDF Upload -> Text Extraction (pdfplumber) -> OCR Fallback -> AI Structured Extraction
-> Deterministic Validation -> Duplicate Detection -> User Review.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict

import pdfplumber
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import compute_sha256
from app.extraction.llm_client import run_ai_structured_extraction
from app.extraction.ocr import extract_text_with_ocr
from app.extraction.validators import validate_extracted_fields
from app.models.entities import Document


def extract_raw_text_from_pdf(file_path: Path) -> str:
    text_chunks = []
    with pdfplumber.open(str(file_path)) as pdf:
        for page in pdf.pages[:10]:
            txt = page.extract_text() or ""
            if txt.strip():
                text_chunks.append(txt)
    return "\n".join(text_chunks).strip()


def process_uploaded_document(
    db: Session,
    user_id: str,
    filename: str,
    doc_type: str,
    file_bytes: bytes,
    storage_path: Path,
    auto_delete_hours: int = 24,
) -> Document:
    """Run extraction pipeline and persist Document record."""
    file_hash = compute_sha256(file_bytes)
    existing = (
        db.query(Document)
        .filter(Document.user_id == user_id, Document.file_hash == file_hash)
        .first()
    )
    is_duplicate = existing is not None

    ext = storage_path.suffix.lower()
    raw_text = ""
    extraction_method = "pdfplumber"
    ocr_warning = ""

    if ext == ".pdf":
        try:
            raw_text = extract_raw_text_from_pdf(storage_path)
        except Exception as exc:
            ocr_warning = f"PDF text layer could not be parsed cleanly: {exc}"

    if len(raw_text) < 40:
        ocr_text, ocr_used, warning = extract_text_with_ocr(storage_path)
        if ocr_used and ocr_text:
            raw_text = ocr_text
            extraction_method = "ocr"
        elif warning:
            ocr_warning = warning

    fields, confidences, ai_method = run_ai_structured_extraction(raw_text, doc_type)
    if extraction_method != "ocr" and ai_method == "ai_assisted":
        extraction_method = "ai_assisted"
    elif extraction_method != "ocr" and not raw_text:
        extraction_method = "ocr_unavailable"

    missing_fields, validation_issues, overall_confidence = validate_extracted_fields(
        fields=fields,
        confidences=confidences,
        doc_type=doc_type,
    )

    if ocr_warning:
        validation_issues.append(
            {
                "severity": "info",
                "field": "document",
                "message": ocr_warning,
            }
        )

    if is_duplicate:
        validation_issues.append(
            {
                "severity": "warning",
                "field": "document",
                "message": f"Duplicate file detected (matches previously uploaded '{existing.filename}').",
            }
        )

    status = "extracted" if raw_text else "needs_manual_review"
    expires_at = datetime.now(timezone.utc) + timedelta(hours=max(1, auto_delete_hours))

    doc = Document(
        user_id=user_id,
        filename=filename,
        document_type=doc_type,
        file_hash=file_hash,
        file_size_bytes=len(file_bytes),
        storage_path=str(storage_path),
        extraction_method=extraction_method,
        status=status,
        overall_confidence=overall_confidence,
        raw_text_preview=raw_text[:2000],
        extracted_fields=fields,
        field_confidences=confidences,
        missing_fields=missing_fields,
        validation_issues=validation_issues,
        is_duplicate=is_duplicate,
        is_synthetic_demo=False,
        expires_at=expires_at,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc
