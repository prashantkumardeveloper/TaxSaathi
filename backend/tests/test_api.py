"""FastAPI integration tests covering health, auth, uploads, tax engine, AIS, reports, and privacy deletion."""

import io
import httpx
import pytest
from reportlab.pdfgen import canvas

from app.core.database import Base, SessionLocal, engine
from app.main import app
from app.services.demo_data import ensure_demo_seed


@pytest.fixture(scope="module", autouse=True)
def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_demo_seed(db)
    finally:
        db.close()


def _sample_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(50, 760, "Employer Name: TestCo India Pvt Ltd")
    c.drawString(50, 740, "Financial Year: FY 2026-27")
    c.drawString(50, 720, "Basic Salary: INR 900,000")
    c.drawString(50, 700, "House Rent Allowance: INR 450,000")
    c.drawString(50, 680, "Gross Salary: INR 1,350,000")
    c.drawString(50, 660, "TDS Deducted: INR 75,000")
    c.showPage()
    c.save()
    return buf.getvalue()


@pytest.mark.asyncio
async def test_health_and_developer_branding():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        dev = await client.get("/api/v1/developer")
        assert dev.status_code == 200
        data = dev.json()
        assert data["name"] == "Prashant Kumar"
        assert data["email"] == "developer.prashant.kumar@gmail.com"
        assert data["mobile"] == "+91 8102985206"


@pytest.mark.asyncio
async def test_demo_dashboard_and_rules():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        dash = await client.get("/api/v1/demo/dashboard")
        assert dash.status_code == 200
        body = dash.json()
        assert body["is_synthetic_demo"] is True
        assert "comparison" in body
        assert "tds_projection" in body

        rules = await client.get("/api/v1/tax/rules?financial_year=FY%202026-27")
        assert rules.status_code == 200
        assert rules.json()["rules"]["standard_deduction_new"] == 75000.0


@pytest.mark.asyncio
async def test_register_upload_review_ais_report_and_delete():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "qa.tester@example.com",
                "full_name": "QA Tester",
                "password": "TestPassword123",
                "city_tier": "metro",
            },
        )
        if reg.status_code == 400:
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "qa.tester@example.com", "password": "TestPassword123"},
            )
            token = login.json()["access_token"]
        else:
            assert reg.status_code == 201
            token = reg.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        upload = await client.post(
            "/api/v1/documents/upload",
            headers=headers,
            data={"document_type": "form16"},
            files={"file": ("test_form16.pdf", _sample_pdf_bytes(), "application/pdf")},
        )
        assert upload.status_code == 201
        doc_id = upload.json()["document"]["id"]
        assert upload.json()["document"]["extracted_fields"]["basic_salary"] == 900000

        review = await client.put(
            f"/api/v1/documents/{doc_id}/review",
            headers=headers,
            json={"extracted_fields": {"tds_deducted": 82000}, "status": "reviewed"},
        )
        assert review.status_code == 200
        assert review.json()["document"]["extracted_fields"]["tds_deducted"] == 82000

        bad_upload = await client.post(
            "/api/v1/documents/upload",
            headers=headers,
            data={"document_type": "form16"},
            files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        )
        assert bad_upload.status_code == 400

        ais = await client.post(
            "/api/v1/ais/records",
            headers=headers,
            json={
                "financial_year": "FY 2026-27",
                "source_category": "FD Interest",
                "payer_name": "SBI Bank",
                "reported_amount": 32000,
                "user_declared_amount": 18000,
                "tds_reported": 3200,
                "tds_claimed": 1800,
            },
        )
        assert ais.status_code == 201
        assert ais.json()["summary"]["mismatch_count"] >= 1

        pdf_resp = await client.post(
            "/api/v1/reports/one-page-pdf",
            headers=headers,
            json={
                "taxpayer_name": "QA Tester",
                "tax_input": {"basic_salary": 900000, "hra_received": 450000},
                "is_demo": False,
            },
        )
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content.startswith(b"%PDF")

        wipe = await client.delete("/api/v1/profile/data", headers=headers)
        assert wipe.status_code == 200
        assert wipe.json()["deleted_documents"] >= 1
