"""One-page PDF Tax Summary Generator using ReportLab."""

import io
from datetime import datetime, timezone
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from app.core.developer import DEVELOPER_INFO


def _fmt_inr(value: float) -> str:
    return f"INR {value:,.0f}"


def generate_one_page_tax_summary_pdf(
    taxpayer_name: str,
    comparison: Dict[str, Any],
    ais_summary: Dict[str, Any],
    is_demo: bool = True,
) -> bytes:
    """Render a crisp single-page A4 PDF tax summary."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header Banner
    c.setFillColor(colors.HexColor("#0F172A"))
    c.rect(0, height - 30 * mm, width, 30 * mm, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(18 * mm, height - 14 * mm, "TaxSaathi — One-Page Tax Planning Summary")
    c.setFont("Helvetica", 9.5)
    c.setFillColor(colors.HexColor("#94A3B8"))
    c.drawString(
        18 * mm,
        height - 21 * mm,
        f"{DEVELOPER_INFO['tagline']}  |  {comparison['financial_year']} ({comparison['assessment_year']})",
    )

    if is_demo:
        c.setFillColor(colors.HexColor("#F59E0B"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawRightString(width - 18 * mm, height - 14 * mm, "SYNTHETIC DEMO REPORT")

    y = height - 40 * mm
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(18 * mm, y, f"Taxpayer: {taxpayer_name}")
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawRightString(
        width - 18 * mm,
        y,
        f"Generated: {datetime.now(timezone.utc).strftime('%d %b %Y, %H:%M UTC')}",
    )

    # Recommendation Highlight Box
    y -= 14 * mm
    rec = comparison["recommended_regime"].upper()
    savings = comparison["tax_savings"]
    c.setFillColor(colors.HexColor("#ECFDF5"))
    c.setStrokeColor(colors.HexColor("#10B981"))
    c.roundRect(18 * mm, y - 4 * mm, width - 36 * mm, 14 * mm, 3, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#065F46"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(
        22 * mm,
        y + 3 * mm,
        f"Recommended Regime: {rec} TAX REGIME   |   Estimated Savings: {_fmt_inr(savings)}",
    )

    # Side-by-side Comparison Table
    new_r = comparison["new_regime"]
    old_r = comparison["old_regime"]
    y -= 14 * mm
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(18 * mm, y, "Old vs New Tax Regime Breakdown")

    y -= 6 * mm
    rows = [
        ("Metric", "New Regime (Default)", "Old Regime"),
        ("Gross Total Income", _fmt_inr(new_r["gross_total_income"]), _fmt_inr(old_r["gross_total_income"])),
        ("Total Deductions & Exemptions", _fmt_inr(new_r["total_deductions"]), _fmt_inr(old_r["total_deductions"])),
        ("Net Taxable Income", _fmt_inr(new_r["taxable_income"]), _fmt_inr(old_r["taxable_income"])),
        ("Slab Tax (Before Rebate)", _fmt_inr(new_r["slab_tax"]), _fmt_inr(old_r["slab_tax"])),
        ("Section 87A Rebate / Relief", _fmt_inr(new_r["rebate_87a"] + new_r["marginal_relief_87a"]), _fmt_inr(old_r["rebate_87a"])),
        ("Surcharge (Net of Relief)", _fmt_inr(new_r["net_surcharge"]), _fmt_inr(old_r["net_surcharge"])),
        ("Health & Education Cess (4%)", _fmt_inr(new_r["health_education_cess"]), _fmt_inr(old_r["health_education_cess"])),
        ("Total Estimated Tax Liability", _fmt_inr(new_r["total_tax_liability"]), _fmt_inr(old_r["total_tax_liability"])),
        ("TDS & Advance Tax Paid", _fmt_inr(new_r["taxes_already_paid"]), _fmt_inr(old_r["taxes_already_paid"])),
        ("Net Payable / (Refund)", _fmt_inr(new_r["net_tax_payable"] - new_r["estimated_refund"]), _fmt_inr(old_r["net_tax_payable"] - old_r["estimated_refund"])),
    ]

    col_x = [18 * mm, 108 * mm, 154 * mm]
    for idx, (label, v_new, v_old) in enumerate(rows):
        if idx == 0:
            c.setFillColor(colors.HexColor("#E2E8F0"))
            c.rect(18 * mm, y - 2 * mm, width - 36 * mm, 6.5 * mm, fill=1, stroke=0)
            c.setFillColor(colors.HexColor("#0F172A"))
            c.setFont("Helvetica-Bold", 9)
        elif idx in (8, 10):
            c.setFillColor(colors.HexColor("#F8FAFC"))
            c.rect(18 * mm, y - 2 * mm, width - 36 * mm, 6.5 * mm, fill=1, stroke=0)
            c.setFillColor(colors.HexColor("#0F172A"))
            c.setFont("Helvetica-Bold", 9)
        else:
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 9)

        c.drawString(col_x[0] + 2 * mm, y, label)
        c.drawString(col_x[1] + 2 * mm, y, v_new)
        c.drawString(col_x[2] + 2 * mm, y, v_old)
        y -= 6.5 * mm

    # AIS Reconciliation Summary
    y -= 6 * mm
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(18 * mm, y, "AIS Reconciliation Snapshot")
    y -= 6 * mm
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#334155"))
    c.drawString(
        18 * mm,
        y,
        f"Entries Checked: {ais_summary.get('total_entries', 0)}   |   "
        f"Mismatches: {ais_summary.get('mismatch_count', 0)}   |   "
        f"Income Gap: {_fmt_inr(ais_summary.get('net_income_gap', 0))}   |   "
        f"TDS Gap: {_fmt_inr(ais_summary.get('net_tds_gap', 0))}",
    )

    # Governing Rules & Disclaimer
    y -= 10 * mm
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(18 * mm, y, "Legal Basis & Planning Disclaimer")
    y -= 5 * mm
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(18 * mm, y, f"Rules Applied: {comparison['governing_act']} ({comparison['effective_from']} to {comparison['effective_to']})")
    y -= 4.5 * mm
    c.drawString(18 * mm, y, comparison["disclaimer"][:115])
    y -= 4.5 * mm
    c.drawString(18 * mm, y, comparison["disclaimer"][115:])

    # Footer with Developer Attribution
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.line(18 * mm, 18 * mm, width - 18 * mm, 18 * mm)
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawString(
        18 * mm,
        12 * mm,
        f"Built by {DEVELOPER_INFO['name']} | {DEVELOPER_INFO['email']} | {DEVELOPER_INFO['mobile']}",
    )
    c.drawRightString(width - 18 * mm, 12 * mm, DEVELOPER_INFO["github_repo"])

    c.showPage()
    c.save()
    return buffer.getvalue()
