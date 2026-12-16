"""Deterministic Monthly TDS Projection & Payable/Refund Estimator."""

from typing import Any, Dict, List

FY_MONTHS = [
    "Apr", "May", "Jun", "Jul", "Aug", "Sep",
    "Oct", "Nov", "Dec", "Jan", "Feb", "Mar",
]


def project_monthly_tds(
    annual_tax_liability: float,
    tds_deducted_ytd: float,
    months_completed: int = 9,
    monthly_tds_history: List[float] | None = None,
) -> Dict[str, Any]:
    """Project remaining monthly TDS across the 12-month financial year (Apr-Mar).

    When TDS deducted YTD exceeds annual tax liability, remaining monthly TDS
    is ₹0 and the excess is reported as an estimated tax refund.
    """
    months_completed = max(0, min(12, int(months_completed)))
    annual_tax_liability = max(0.0, float(annual_tax_liability))
    tds_deducted_ytd = max(0.0, float(tds_deducted_ytd))

    remaining_tax = max(0.0, round(annual_tax_liability - tds_deducted_ytd, 2))
    remaining_months = 12 - months_completed
    projected_monthly_tds = (
        round(remaining_tax / remaining_months, 2) if remaining_months > 0 else 0.0
    )

    if monthly_tds_history and len(monthly_tds_history) >= months_completed and months_completed > 0:
        actual_series = [round(float(x), 2) for x in monthly_tds_history[:months_completed]]
    elif months_completed > 0:
        avg_past = round(tds_deducted_ytd / months_completed, 2)
        actual_series = [avg_past] * months_completed
        # Absorb fractional-paise rounding drift in the latest completed month so sum == tds_deducted_ytd
        drift = round(tds_deducted_ytd - sum(actual_series), 2)
        actual_series[-1] = round(actual_series[-1] + drift, 2)
    else:
        actual_series = []

    schedule: List[Dict[str, Any]] = []
    cumulative = 0.0
    for idx, month in enumerate(FY_MONTHS):
        if idx < months_completed:
            tds_amt = actual_series[idx]
            kind = "actual"
        else:
            tds_amt = projected_monthly_tds
            kind = "projected"
        cumulative = round(cumulative + tds_amt, 2)
        schedule.append(
            {
                "month": month,
                "month_index": idx + 1,
                "status": kind,
                "monthly_tds": tds_amt,
                "cumulative_tds": cumulative,
                "target_cumulative": round((annual_tax_liability / 12.0) * (idx + 1), 2),
            }
        )

    estimated_refund = round(max(0.0, cumulative - annual_tax_liability), 2)
    net_payable = round(max(0.0, annual_tax_liability - cumulative), 2)
    status = "refund" if estimated_refund > 0 else ("payable" if net_payable > 0 else "settled")

    return {
        "annual_tax_liability": round(annual_tax_liability, 2),
        "tds_deducted_ytd": round(tds_deducted_ytd, 2),
        "months_completed": months_completed,
        "remaining_months": remaining_months,
        "remaining_tax_to_deduct": remaining_tax,
        "recommended_monthly_tds": projected_monthly_tds,
        "estimated_year_end_balance": round(annual_tax_liability - cumulative, 2),
        "estimated_refund": estimated_refund,
        "net_tax_payable": net_payable,
        "refund_or_payable_status": status,
        "schedule": schedule,
    }
