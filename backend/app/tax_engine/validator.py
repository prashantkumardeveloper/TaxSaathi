"""Deterministic validation of salary components, deductions, and TDS figures."""

from typing import Dict, List


def validate_tax_inputs(payload: Dict) -> List[Dict[str, str]]:
    """Return structured validation warnings/errors without mutating inputs."""
    issues: List[Dict[str, str]] = []

    basic = float(payload.get("basic_salary", 0) or 0)
    da = float(payload.get("da", 0) or 0)
    hra = float(payload.get("hra_received", 0) or 0)
    special = float(payload.get("special_allowance", 0) or 0)
    bonus = float(payload.get("bonus_and_variable", 0) or 0)
    perquisites = float(payload.get("perquisites", 0) or 0)
    tds = float(payload.get("tds_already_paid", 0) or 0)
    rent_paid = float(payload.get("rent_paid", 0) or 0)
    employer_nps = float(payload.get("section_80ccd2_employer_nps", 0) or 0)

    gross_salary = basic + da + hra + special + bonus + perquisites

    if gross_salary <= 0 and float(payload.get("freelance_gross_receipts", 0) or 0) <= 0:
        issues.append(
            {
                "severity": "error",
                "field": "gross_salary",
                "message": "Total salary and freelance receipts cannot both be zero.",
            }
        )

    if basic > 0 and hra > basic * 0.65:
        issues.append(
            {
                "severity": "warning",
                "field": "hra_received",
                "message": "HRA exceeds 65% of Basic salary; verify Form 16 / payslip breakup.",
            }
        )

    if rent_paid > 100_000 and hra == 0:
        issues.append(
            {
                "severity": "info",
                "field": "rent_paid",
                "message": "Rent paid is entered while HRA received is zero. You may examine Section 80GG eligibility under Old Regime.",
            }
        )

    if tds > gross_salary + float(payload.get("other_income", 0) or 0) and gross_salary > 0:
        issues.append(
            {
                "severity": "error",
                "field": "tds_already_paid",
                "message": "TDS already deducted cannot exceed total gross income.",
            }
        )

    if employer_nps > 0 and basic + da > 0 and employer_nps > (basic + da) * 0.14:
        issues.append(
            {
                "severity": "warning",
                "field": "section_80ccd2_employer_nps",
                "message": "Employer NPS contribution exceeds 14% of (Basic + DA); excess above statutory cap is disallowed.",
            }
        )

    return issues
