"""Unit tests for PDF upload extraction, OCR fallback, arithmetic validation, and duplicate detection."""

import io
from pathlib import Path

from reportlab.pdfgen import canvas
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.extraction.pipeline import process_uploaded_document


def _make_synthetic_form16_pdf(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 780
    for line in lines:
        c.drawString(50, y, line)
        y -= 22
    c.showPage()
    c.save()
    return buf.getvalue()


def test_pdfplumber_extraction_and_duplicate_detection(tmp_path: Path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    pdf_bytes = _make_synthetic_form16_pdf(
        [
            "FORM 16 PART B - SYNTHETIC TEST DOCUMENT",
            "Employer Name: Horizon Tech India Pvt Ltd",
            "Financial Year: FY 2026-27",
            "Basic Salary: INR 800,000",
            "House Rent Allowance: INR 400,000",
            "Special Allowance: INR 300,000",
            "Gross Salary: INR 1,500,000",
            "Section 80C: INR 150,000",
            "TDS Deducted: INR 110,000",
        ]
    )
    p1 = tmp_path / "f1.pdf"
    p1.write_bytes(pdf_bytes)

    doc1 = process_uploaded_document(
        db=db,
        user_id="test-user",
        filename="synthetic_form16.pdf",
        doc_type="form16",
        file_bytes=pdf_bytes,
        storage_path=p1,
    )
    assert doc1.is_duplicate is False
    assert doc1.extracted_fields["basic_salary"] == 800_000
    assert doc1.extracted_fields["hra_received"] == 400_000
    assert doc1.extracted_fields["gross_salary"] == 1_500_000
    assert doc1.extracted_fields["tds_deducted"] == 110_000
    assert doc1.overall_confidence >= 0.8

    # Upload identical bytes again -> duplicate flag must trigger
    p2 = tmp_path / "f2.pdf"
    p2.write_bytes(pdf_bytes)
    doc2 = process_uploaded_document(
        db=db,
        user_id="test-user",
        filename="synthetic_form16_copy.pdf",
        doc_type="form16",
        file_bytes=pdf_bytes,
        storage_path=p2,
    )
    assert doc2.is_duplicate is True
    assert any("Duplicate" in i["message"] for i in doc2.validation_issues)
    db.close()


def test_arithmetic_mismatch_and_ocr_fallback(tmp_path: Path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'test_ocr.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    # Empty PDF triggers OCR fallback
    empty_pdf = _make_synthetic_form16_pdf([])
    p = tmp_path / "scanned.pdf"
    p.write_bytes(empty_pdf)

    monkeypatch.setattr(
        "app.extraction.pipeline.extract_text_with_ocr",
        lambda _path: (
            "Employer: Scanned Corp\nBasic Salary: 600000\nHRA: 200000\nGross Salary: 950000\nTDS Deducted: 45000",
            True,
            "",
        ),
    )

    doc = process_uploaded_document(
        db=db,
        user_id="test-user",
        filename="scanned_form16.pdf",
        doc_type="form16",
        file_bytes=empty_pdf,
        storage_path=p,
    )
    assert doc.extraction_method == "ocr"
    assert doc.extracted_fields["basic_salary"] == 600_000
    assert doc.extracted_fields["gross_salary"] == 950_000
    # 600k + 200k = 800k != 950k -> arithmetic mismatch warning expected
    assert any("Arithmetic mismatch" in i["message"] for i in doc.validation_issues)
    db.close()


def test_extracted_tds_exceeding_gross_is_warning_not_invalid_error(tmp_path: Path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test_tds.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    pdf_bytes = _make_synthetic_form16_pdf(
        [
            "Employer Name: Delta Corp",
            "Financial Year: FY 2026-27",
            "Basic Salary: INR 500,000",
            "Gross Salary: INR 500,000",
            "TDS Deducted: INR 520,000",
        ]
    )
    p = tmp_path / "high_tds.pdf"
    p.write_bytes(pdf_bytes)

    doc = process_uploaded_document(
        db=db,
        user_id="test-user",
        filename="high_tds_form16.pdf",
        doc_type="form16",
        file_bytes=pdf_bytes,
        storage_path=p,
    )
    tds_issues = [i for i in doc.validation_issues if i["field"] == "tds_deducted"]
    assert len(tds_issues) == 1
    assert tds_issues[0]["severity"] == "warning"
    db.close()
