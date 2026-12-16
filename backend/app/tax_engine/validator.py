"""Deterministic validation of salary components, 44ADA eligibility, deductions, and TDS figures."""

from typing import Dict, List


def evaluate_44ada_eligibility(
    gross_receipts: float,
    cash_receipts_pct: float,
    declared_profit_pct: float,
    presumptive_enabled: bool,
) -> Dict[str, object]:
    """Validate Section 44ADA (1961 Act) / Section 58 (2025 Act) conditions."""
    if gross_receipts <= 0 or not presumptive_enabled:
        return {"eligible": False, "applicable_limit": 5_000_000.0, "reason": ""}

    cash_pct = max(0.0, min(100.0, float(cash_receipts_pct)))
    applicable_limit = 7_500_000.0 if cash_pct <= 5.0 else 5_000_000.0

    if gross_receipts > applicable_limit:
        return {
            "eligible": False,
            "applicable_limit": applicable_limit,
            "reason": (
                f"Gross professional receipts (₹{gross_receipts:,.0f}) exceed the Section 44ADA / Sec 58 limit "
                f"of ₹{applicable_limit:,.0f} (cash receipts: {cash_pct:.1f}%). Books of account & tax audit apply; "
                "using actual expenses instead of presumptive deduction."
            ),
        }

    if declared_profit_pct < 50.0:
        return {
            "eligible": False,
            "applicable_limit": applicable_limit,
            "reason": (
                f"Declared presumptive profit ({declared_profit_pct:.1f}%) is below the statutory 50% minimum "
                "under Section 44ADA / Sec 58. Books of account & tax audit apply if total income exceeds basic exemption."
            ),
        }

    return {"eligible": True, "applicable_limit": applicable_limit, "reason": ""}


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

    savings_int = float(payload.get("savings_interest", 0) or 0)
    fd_int = float(payload.get("fd_and_other_interest", 0) or 0)
    dividend = float(payload.get("dividend_income", 0) or 0)
    freelance_gross = float(payload.get("freelance_gross_receipts", 0) or 0)
    stcg_111a = float(payload.get("stcg_111a_gains", 0) or 0)
    ltcg_112a = float(payload.get("ltcg_112a_gains", 0) or 0)

    gross_salary = basic + da + hra + special + bonus + perquisites
    total_gross_receipts = (
        gross_salary + freelance_gross + savings_int + fd_int + dividend + stcg_111a + ltcg_112a
    )

    if total_gross_receipts <= 0:
        issues.append(
            {
                "severity": "error",
                "field": "gross_salary",
                "message": "Total income across salary, freelance, interest, and capital gains cannot be zero.",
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
                "message": "Rent paid is entered while HRA received is zero. Examine Section 80GG (1961) / Sec 132 (2025) under Old Regime.",
            }
        )

    # TDS exceeding final tax liability is VALID and represents a tax refund.
    # Only warn softly if TDS exceeds total gross receipts across all income heads (possible typo).
    if tds > total_gross_receipts > 0:
        issues.append(
            {
                "severity": "warning",
                "field": "tds_already_paid",
                "message": "TDS already deducted exceeds total gross receipts; verify decimal entry (excess TDS over tax liability is refundable).",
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

    if freelance_gross > 0:
        presumptive = bool(payload.get("freelance_presumptive_44ada", True))
        cash_pct = float(payload.get("freelance_cash_receipts_pct", 0.0) or 0.0)
        profit_pct = float(payload.get("freelance_declared_profit_pct", 50.0) or 50.0)
        actual_exp = float(payload.get("freelance_actual_expenses", 0.0) or 0.0)

        elig = evaluate_44ada_eligibility(freelance_gross, cash_pct, profit_pct, presumptive)
        if presumptive and not elig["eligible"] and elig["reason"]:
            issues.append(
                {
                    "severity": "warning",
                    "field": "freelance_gross_receipts",
                    "message": str(elig["reason"]),
                }
            )
        if presumptive and elig["eligible"] and actual_exp > 0:
            issues.append(
                {
                    "severity": "info",
                    "field": "freelance_actual_expenses",
                    "message": "Under Section 44ADA / Sec 58 presumptive mode, actual business expenses are deemed included in the 50% deduction and are not separately subtracted.",
                }
            )

    return issues
