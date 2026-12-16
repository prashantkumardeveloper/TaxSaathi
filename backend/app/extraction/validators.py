"""Deterministic validation, arithmetic consistency checks, and confidence scoring."""

from typing import Any, Dict, List, Tuple

CRITICAL_FIELDS_BY_TYPE = {
    "form16": [
        "employer_name",
        "financial_year",
        "basic_salary",
        "gross_salary",
        "tds_deducted",
    ],
    "payslip": [
        "employer_name",
        "pay_period",
        "basic_salary",
        "hra_received",
        "gross_salary",
        "tds_deducted",
    ],
}


def validate_extracted_fields(
    fields: Dict[str, Any],
    confidences: Dict[str, float],
    doc_type: str,
) -> Tuple[List[str], List[Dict[str, str]], float]:
    """Verify AI/parser proposals with deterministic rules.

    Returns (missing_fields, validation_issues, overall_confidence).
    """
    critical = CRITICAL_FIELDS_BY_TYPE.get(doc_type, CRITICAL_FIELDS_BY_TYPE["form16"])
    missing_fields: List[str] = []
    issues: List[Dict[str, str]] = []

    for f in critical:
        val = fields.get(f)
        if val is None or val == "" or (isinstance(val, (int, float)) and val == 0 and f != "tds_deducted"):
            missing_fields.append(f)

    basic = float(fields.get("basic_salary", 0) or 0)
    da = float(fields.get("da", 0) or 0)
    hra = float(fields.get("hra_received", 0) or 0)
    special = float(fields.get("special_allowance", 0) or 0)
    bonus = float(fields.get("bonus_and_variable", 0) or 0)
    perquisites = float(fields.get("perquisites", 0) or 0)
    gross = float(fields.get("gross_salary", 0) or 0)
    tds = float(fields.get("tds_deducted", 0) or 0)

    component_sum = round(basic + da + hra + special + bonus + perquisites, 2)

    if gross > 0 and component_sum > 0 and abs(gross - component_sum) > 100:
        issues.append(
            {
                "severity": "warning",
                "field": "gross_salary",
                "message": (
                    f"Arithmetic mismatch: Gross Salary (₹{gross:,.0f}) differs from sum of components "
                    f"(₹{component_sum:,.0f}) by ₹{abs(gross - component_sum):,.0f}. Please review."
                ),
            }
        )

    # Note: TDS exceeding estimated tax liability is valid (refund case).
    # Only emit a non-blocking warning if extracted TDS exceeds entire Gross Salary.
    if tds > gross > 0:
        issues.append(
            {
                "severity": "warning",
                "field": "tds_deducted",
                "message": (
                    "Extracted TDS exceeds Gross Salary in this document. "
                    "Verify if TDS includes prior-employer/other-income tax (excess TDS is refundable)."
                ),
            }
        )

    if float(fields.get("section_80c", 0) or 0) > 150_000:
        issues.append(
            {
                "severity": "warning",
                "field": "section_80c",
                "message": "Section 80C exceeds statutory cap of ₹1,50,000; tax engine will cap it.",
            }
        )

    if basic < 0 or gross < 0 or tds < 0:
        issues.append(
            {
                "severity": "error",
                "field": "basic_salary",
                "message": "Negative salary or TDS values are invalid.",
            }
        )

    # Overall confidence weighted across critical fields
    scores = [float(confidences.get(f, 0.5)) for f in critical]
    if issues:
        penalty = min(0.25, 0.08 * len(issues))
    else:
        penalty = 0.0
    overall = round(max(0.1, min(0.99, (sum(scores) / max(1, len(scores))) - penalty)), 2)

    return missing_fields, issues, overall
