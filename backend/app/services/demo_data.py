"""Realistic synthetic demo data seeder for TaxSaathi.

All values are strictly synthetic for demonstration and never represent real taxpayers.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.entities import AISRecord, Document, User

SYNTHETIC_DEMO_TAX_PROFILE: Dict[str, Any] = {
    "financial_year": "FY 2026-27",
    "age_category": "below_60",
    "city_type": "metro",
    "employment_type": "salaried",
    "basic_salary": 900_000.0,
    "da": 0.0,
    "hra_received": 450_000.0,
    "special_allowance": 320_000.0,
    "bonus_and_variable": 180_000.0,
    "perquisites": 0.0,
    "professional_tax": 2_400.0,
    "savings_interest": 14_500.0,
    "fd_and_other_interest": 28_000.0,
    "dividend_income": 6_500.0,
    "freelance_gross_receipts": 0.0,
    "freelance_presumptive_44ada": True,
    "freelance_actual_expenses": 0.0,
    "rent_paid": 360_000.0,  # ₹30,000/month
    "lta_exemption": 25_000.0,
    "section_80c": 150_000.0,
    "section_80ccd1b_nps": 50_000.0,
    "section_80ccd2_employer_nps": 72_000.0,
    "section_80d_self": 25_000.0,
    "section_80d_parents": 35_000.0,
    "parents_senior_citizen": True,
    "section_24b_home_loan_interest": 0.0,
    "other_chapter_via_deductions": 0.0,
    "tds_already_paid": 148_500.0,
    "advance_tax_paid": 0.0,
}

SYNTHETIC_DEADLINES_FY_2026_27: List[Dict[str, Any]] = [
    {
        "id": "adv-q1",
        "title": "Advance Tax Installment – Q1 (15%)",
        "due_date": "2026-06-15",
        "category": "Advance Tax",
        "applicability": "If net tax liability after TDS exceeds ₹10,000",
        "status": "completed",
        "priority": "medium",
    },
    {
        "id": "form16-issue",
        "title": "Employer Form 16 Issuance (Previous FY 2025-26)",
        "due_date": "2026-06-15",
        "category": "Form 16 / TDS",
        "applicability": "All salaried employees",
        "status": "completed",
        "priority": "high",
    },
    {
        "id": "itr-fy2526",
        "title": "ITR Filing Due Date (Salaried – FY 2025-26 / AY 2026-27)",
        "due_date": "2026-07-31",
        "category": "ITR Filing",
        "applicability": "Salaried & non-audit taxpayers (ITR-1 / ITR-2)",
        "status": "completed",
        "priority": "high",
    },
    {
        "id": "adv-q2",
        "title": "Advance Tax Installment – Q2 (45% cumulative)",
        "due_date": "2026-09-15",
        "category": "Advance Tax",
        "applicability": "Freelancers & secondary-income earners",
        "status": "completed",
        "priority": "medium",
    },
    {
        "id": "adv-q3",
        "title": "Advance Tax Installment – Q3 (75% cumulative)",
        "due_date": "2026-12-15",
        "category": "Advance Tax",
        "applicability": "Freelancers & interest/capital-gain earners",
        "status": "upcoming",
        "priority": "high",
    },
    {
        "id": "inv-proof",
        "title": "Employer Investment Proof Submission (80C / 80D / HRA)",
        "due_date": "2027-01-31",
        "category": "Employer Payroll",
        "applicability": "Salaried employees opting Old Regime or Employer NPS",
        "status": "upcoming",
        "priority": "high",
    },
    {
        "id": "adv-q4",
        "title": "Advance Tax Installment – Q4 (100% cumulative)",
        "due_date": "2027-03-15",
        "category": "Advance Tax",
        "applicability": "If net payable tax exceeds ₹10,000 after TDS",
        "status": "upcoming",
        "priority": "high",
    },
    {
        "id": "fy-close-taxsave",
        "title": "Last Date for FY 2026-27 Tax-Saving Investments (80C / 80D / NPS)",
        "due_date": "2027-03-31",
        "category": "Tax Planning",
        "applicability": "Old Regime taxpayers & 80CCD(2) payroll elections",
        "status": "upcoming",
        "priority": "medium",
    },
    {
        "id": "itr-fy2627",
        "title": "ITR Filing Due Date (Salaried – FY 2026-27 / AY 2027-28)",
        "due_date": "2027-07-31",
        "category": "ITR Filing",
        "applicability": "Salaried & non-audit individuals (ITR-1 / ITR-2)",
        "status": "upcoming",
        "priority": "high",
    },
]


def ensure_demo_seed(db: Session) -> User:
    """Idempotently seed the synthetic demo user, documents, and AIS entries."""
    demo_user = db.query(User).filter(User.id == "demo-user").first()
    if not demo_user:
        demo_user = User(
            id="demo-user",
            email="aarav.demo@example.com",
            full_name="Aarav Sharma (Synthetic Demo)",
            hashed_password=hash_password("DemoPass@2026"),
            pan_masked="ABCDE****F",
            employer_name="TechNova India Pvt. Ltd. (Synthetic)",
            age_category="below_60",
            employment_type="salaried",
            city_tier="metro",
            financial_year="FY 2026-27",
            preferred_regime="new",
            is_demo=True,
            auto_delete_hours=720,
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

    existing_docs = db.query(Document).filter(Document.user_id == "demo-user").count()
    if existing_docs == 0:
        now = datetime.now(timezone.utc)
        form16_doc = Document(
            id="demo-doc-form16",
            user_id="demo-user",
            filename="Synthetic_Form16_FY2026_27_Demo.pdf",
            document_type="form16",
            file_hash="synthetic-demo-form16-hash",
            file_size_bytes=48210,
            storage_path="",
            extraction_method="demo",
            status="reviewed",
            overall_confidence=0.96,
            raw_text_preview=(
                "[SYNTHETIC DEMO DATA] Form 16 Part B - Employer: TechNova India Pvt. Ltd. | "
                "FY 2026-27 | Gross Salary: ₹18,50,000 | Basic: ₹9,00,000 | HRA: ₹4,50,000 | "
                "Special Allowance: ₹3,20,000 | Variable Bonus: ₹1,80,000 | TDS Deducted: ₹1,48,500"
            ),
            extracted_fields={
                "employer_name": "TechNova India Pvt. Ltd. (Synthetic)",
                "financial_year": "FY 2026-27",
                "document_type": "form16",
                "pay_period": "Apr 2026 – Dec 2026 (Annualized)",
                "basic_salary": 900_000.0,
                "da": 0.0,
                "hra_received": 450_000.0,
                "special_allowance": 320_000.0,
                "bonus_and_variable": 180_000.0,
                "perquisites": 0.0,
                "gross_salary": 1_850_000.0,
                "professional_tax": 2_400.0,
                "section_80c": 150_000.0,
                "section_80d_self": 25_000.0,
                "section_80ccd1b_nps": 50_000.0,
                "section_80ccd2_employer_nps": 72_000.0,
                "tds_deducted": 148_500.0,
                "rent_paid": 360_000.0,
            },
            field_confidences={
                "employer_name": 0.99,
                "financial_year": 0.99,
                "basic_salary": 0.98,
                "hra_received": 0.97,
                "special_allowance": 0.95,
                "bonus_and_variable": 0.94,
                "gross_salary": 0.99,
                "tds_deducted": 0.98,
                "rent_paid": 0.89,
            },
            missing_fields=[],
            validation_issues=[],
            is_duplicate=False,
            is_synthetic_demo=True,
            expires_at=now + timedelta(days=365),
        )
        payslip_doc = Document(
            id="demo-doc-payslip-dec",
            user_id="demo-user",
            filename="Synthetic_Payslip_Dec2026_Demo.pdf",
            document_type="payslip",
            file_hash="synthetic-demo-payslip-dec-hash",
            file_size_bytes=21480,
            storage_path="",
            extraction_method="demo",
            status="extracted",
            overall_confidence=0.93,
            raw_text_preview=(
                "[SYNTHETIC DEMO DATA] Monthly Payslip - December 2026 | Basic: ₹75,000 | "
                "HRA: ₹37,500 | Special Allowance: ₹26,667 | Monthly TDS: ₹16,500"
            ),
            extracted_fields={
                "employer_name": "TechNova India Pvt. Ltd. (Synthetic)",
                "financial_year": "FY 2026-27",
                "document_type": "payslip",
                "pay_period": "December 2026",
                "basic_salary": 75_000.0,
                "da": 0.0,
                "hra_received": 37_500.0,
                "special_allowance": 26_667.0,
                "bonus_and_variable": 0.0,
                "perquisites": 0.0,
                "gross_salary": 139_167.0,
                "professional_tax": 200.0,
                "section_80c": 12_500.0,
                "section_80d_self": 0.0,
                "section_80ccd1b_nps": 0.0,
                "section_80ccd2_employer_nps": 6_000.0,
                "tds_deducted": 16_500.0,
                "rent_paid": 30_000.0,
            },
            field_confidences={
                "employer_name": 0.98,
                "pay_period": 0.96,
                "basic_salary": 0.96,
                "hra_received": 0.95,
                "gross_salary": 0.97,
                "tds_deducted": 0.95,
            },
            missing_fields=[],
            validation_issues=[],
            is_duplicate=False,
            is_synthetic_demo=True,
            expires_at=now + timedelta(days=365),
        )
        db.add_all([form16_doc, payslip_doc])
        db.commit()

    existing_ais = db.query(AISRecord).filter(AISRecord.user_id == "demo-user").count()
    if existing_ais == 0:
        ais_rows = [
            AISRecord(
                user_id="demo-user",
                financial_year="FY 2026-27",
                source_category="Salary (Sec 192)",
                payer_name="TechNova India Pvt. Ltd. (Synthetic)",
                reported_amount=1_850_000.0,
                user_declared_amount=1_850_000.0,
                tds_reported=148_500.0,
                tds_claimed=148_500.0,
                is_synthetic_demo=True,
            ),
            AISRecord(
                user_id="demo-user",
                financial_year="FY 2026-27",
                source_category="FD Interest (Sec 194A)",
                payer_name="HDFC Bank Ltd. (Synthetic)",
                reported_amount=42_200.0,
                user_declared_amount=28_000.0,
                tds_reported=4_220.0,
                tds_claimed=2_800.0,
                is_synthetic_demo=True,
            ),
            AISRecord(
                user_id="demo-user",
                financial_year="FY 2026-27",
                source_category="Savings Bank Interest",
                payer_name="ICICI Bank Ltd. (Synthetic)",
                reported_amount=14_500.0,
                user_declared_amount=14_500.0,
                tds_reported=0.0,
                tds_claimed=0.0,
                is_synthetic_demo=True,
            ),
            AISRecord(
                user_id="demo-user",
                financial_year="FY 2026-27",
                source_category="Equity Dividend (Sec 194)",
                payer_name="NSDL / CDSL Listed Equities (Synthetic)",
                reported_amount=8_900.0,
                user_declared_amount=6_500.0,
                tds_reported=0.0,
                tds_claimed=0.0,
                is_synthetic_demo=True,
            ),
        ]
        db.add_all(ais_rows)
        db.commit()

    return demo_user
