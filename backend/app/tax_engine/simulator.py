"""What-if Tax Optimization Simulator for 80C, 80D, NPS, and Home Loan scenarios."""

from dataclasses import replace
from typing import Any, Dict, List

from app.tax_engine.calculator import TaxInput, calculate_tax_comparison


def run_what_if_simulation(
    base_input: TaxInput,
    extra_80c: float = 0.0,
    extra_80d: float = 0.0,
    extra_nps_80ccd1b: float = 0.0,
    extra_employer_nps_80ccd2: float = 0.0,
    extra_home_loan_24b: float = 0.0,
    extra_rent_paid: float = 0.0,
) -> Dict[str, Any]:
    """Compare baseline tax liability against a user-simulated deduction scenario."""
    baseline = calculate_tax_comparison(base_input)

    simulated_input = replace(
        base_input,
        section_80c=base_input.section_80c + max(0.0, extra_80c),
        section_80d_self=base_input.section_80d_self + max(0.0, extra_80d),
        section_80ccd1b_nps=base_input.section_80ccd1b_nps + max(0.0, extra_nps_80ccd1b),
        section_80ccd2_employer_nps=(
            base_input.section_80ccd2_employer_nps + max(0.0, extra_employer_nps_80ccd2)
        ),
        section_24b_home_loan_interest=(
            base_input.section_24b_home_loan_interest + max(0.0, extra_home_loan_24b)
        ),
        rent_paid=base_input.rent_paid + max(0.0, extra_rent_paid),
    )
    simulated = calculate_tax_comparison(simulated_input)

    base_best = min(
        baseline["new_regime"]["total_tax_liability"],
        baseline["old_regime"]["total_tax_liability"],
    )
    sim_best = min(
        simulated["new_regime"]["total_tax_liability"],
        simulated["old_regime"]["total_tax_liability"],
    )

    return {
        "baseline": baseline,
        "simulated": simulated,
        "baseline_best_tax": base_best,
        "simulated_best_tax": sim_best,
        "additional_tax_saved": round(max(0.0, base_best - sim_best), 0),
        "new_regime_delta": round(
            baseline["new_regime"]["total_tax_liability"]
            - simulated["new_regime"]["total_tax_liability"],
            0,
        ),
        "old_regime_delta": round(
            baseline["old_regime"]["total_tax_liability"]
            - simulated["old_regime"]["total_tax_liability"],
            0,
        ),
        "levers_applied": {
            "extra_80c": extra_80c,
            "extra_80d": extra_80d,
            "extra_nps_80ccd1b": extra_nps_80ccd1b,
            "extra_employer_nps_80ccd2": extra_employer_nps_80ccd2,
            "extra_home_loan_24b": extra_home_loan_24b,
            "extra_rent_paid": extra_rent_paid,
        },
    }


def generate_optimization_suggestions(base_input: TaxInput) -> List[Dict[str, Any]]:
    """Suggest deterministic tax-saving levers based on remaining headroom."""
    suggestions: List[Dict[str, Any]] = []
    basic_da = base_input.basic_salary + base_input.da
    max_emp_nps = round(basic_da * 0.14, 0) if basic_da > 0 else 0.0

    if max_emp_nps > base_input.section_80ccd2_employer_nps:
        headroom = max_emp_nps - base_input.section_80ccd2_employer_nps
        sim = run_what_if_simulation(base_input, extra_employer_nps_80ccd2=headroom)
        if sim["additional_tax_saved"] > 0:
            suggestions.append(
                {
                    "id": "80ccd2",
                    "title": "Employer NPS Contribution (Sec 80CCD(2))",
                    "description": f"Available under BOTH New & Old regimes up to 14% of Basic+DA (headroom: ₹{int(headroom):,}).",
                    "estimated_savings": sim["additional_tax_saved"],
                }
            )

    if base_input.section_80c < 150_000:
        headroom = 150_000 - base_input.section_80c
        sim = run_what_if_simulation(base_input, extra_80c=headroom)
        suggestions.append(
            {
                "id": "80c",
                "title": "Maximize Section 80C (PPF / ELSS / EPF)",
                "description": f"Remaining Old Regime 80C headroom of ₹{int(headroom):,}.",
                "estimated_savings": sim["old_regime_delta"],
            }
        )

    if base_input.section_80ccd1b_nps < 50_000:
        headroom = 50_000 - base_input.section_80ccd1b_nps
        sim = run_what_if_simulation(base_input, extra_nps_80ccd1b=headroom)
        suggestions.append(
            {
                "id": "80ccd1b",
                "title": "Self NPS Contribution (Sec 80CCD(1B))",
                "description": f"Extra ₹{int(headroom):,} deduction over 80C in Old Regime.",
                "estimated_savings": sim["old_regime_delta"],
            }
        )

    if base_input.section_80d_self < 25_000:
        headroom = 25_000 - base_input.section_80d_self
        sim = run_what_if_simulation(base_input, extra_80d=headroom)
        suggestions.append(
            {
                "id": "80d",
                "title": "Health Insurance Premium (Sec 80D)",
                "description": f"Up to ₹25,000 for self/family (₹50,000 for senior citizens) in Old Regime.",
                "estimated_savings": sim["old_regime_delta"],
            }
        )

    return suggestions
