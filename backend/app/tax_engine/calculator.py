"""Deterministic Indian Income Tax Calculator (Old & New Regimes).

AI never decides final tax values. Every rupee is computed from verified rules
in `app.tax_engine.rules` with full slab, rebate, surcharge, marginal relief,
and cess transparency.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from app.tax_engine.hra import calculate_hra_exemption
from app.tax_engine.registry import get_rules
from app.tax_engine.rules.fy_2026_27 import FinancialYearRules, SurchargeTier, TaxSlab
from app.tax_engine.validator import validate_tax_inputs


@dataclass
class TaxInput:
    financial_year: str = "FY 2026-27"
    age_category: str = "below_60"  # below_60 | senior_60_79 | super_senior_80_plus
    city_type: str = "metro"  # metro | non_metro
    employment_type: str = "salaried"  # salaried | freelancer | both

    # Salary & Income
    basic_salary: float = 0.0
    da: float = 0.0
    hra_received: float = 0.0
    special_allowance: float = 0.0
    bonus_and_variable: float = 0.0
    perquisites: float = 0.0
    professional_tax: float = 0.0

    # Other & Freelance Income
    savings_interest: float = 0.0
    fd_and_other_interest: float = 0.0
    dividend_income: float = 0.0
    freelance_gross_receipts: float = 0.0
    freelance_presumptive_44ada: bool = True
    freelance_actual_expenses: float = 0.0

    # Deductions & Exemptions
    rent_paid: float = 0.0
    lta_exemption: float = 0.0
    section_80c: float = 0.0
    section_80ccd1b_nps: float = 0.0
    section_80ccd2_employer_nps: float = 0.0
    section_80d_self: float = 0.0
    section_80d_parents: float = 0.0
    parents_senior_citizen: bool = False
    section_24b_home_loan_interest: float = 0.0
    other_chapter_via_deductions: float = 0.0

    # Taxes already paid
    tds_already_paid: float = 0.0
    advance_tax_paid: float = 0.0


def _compute_slab_tax(taxable_income: float, slabs: List[TaxSlab]) -> Tuple[float, List[Dict[str, Any]]]:
    if taxable_income <= 0:
        return 0.0, [
            {
                "slab_label": f"₹{int(s.lower_limit):,} – {'Above' if s.upper_limit is None else f'₹{int(s.upper_limit):,}'}",
                "rate_percent": round(s.rate * 100, 2),
                "taxable_amount": 0.0,
                "tax_amount": 0.0,
            }
            for s in slabs
        ]

    total_tax = 0.0
    breakdown: List[Dict[str, Any]] = []
    for slab in slabs:
        upper = slab.upper_limit if slab.upper_limit is not None else float("inf")
        if taxable_income > slab.lower_limit:
            taxable_in_slab = min(taxable_income, upper) - slab.lower_limit
        else:
            taxable_in_slab = 0.0
        slab_tax = round(taxable_in_slab * slab.rate, 2)
        total_tax += slab_tax
        breakdown.append(
            {
                "slab_label": (
                    f"Above ₹{int(slab.lower_limit):,}"
                    if slab.upper_limit is None
                    else f"₹{int(slab.lower_limit):,} – ₹{int(slab.upper_limit):,}"
                ),
                "rate_percent": round(slab.rate * 100, 2),
                "taxable_amount": round(taxable_in_slab, 2),
                "tax_amount": slab_tax,
            }
        )
    return round(total_tax, 2), breakdown


def _compute_surcharge_with_marginal_relief(
    taxable_income: float,
    tax_after_rebate: float,
    slabs: List[TaxSlab],
    tiers: List[SurchargeTier],
    rebate_fn,
) -> Tuple[float, float, float]:
    """Return (gross_surcharge, surcharge_marginal_relief, net_surcharge)."""
    if tax_after_rebate <= 0 or not tiers:
        return 0.0, 0.0, 0.0

    applicable_tier: Optional[SurchargeTier] = None
    for tier in tiers:
        if taxable_income > tier.threshold:
            applicable_tier = tier

    if applicable_tier is None:
        return 0.0, 0.0, 0.0

    gross_surcharge = round(tax_after_rebate * applicable_tier.rate, 2)
    total_with_surcharge = tax_after_rebate + gross_surcharge

    # Tax + surcharge exactly at threshold T
    threshold = applicable_tier.threshold
    tax_at_threshold, _ = _compute_slab_tax(threshold, slabs)
    tax_at_threshold_after_rebate = rebate_fn(threshold, tax_at_threshold)[0]
    prev_rate = 0.0
    for tier in tiers:
        if tier.threshold < threshold:
            prev_rate = tier.rate
    total_at_threshold = tax_at_threshold_after_rebate * (1.0 + prev_rate)

    max_payable_with_relief = total_at_threshold + (taxable_income - threshold)
    if total_with_surcharge > max_payable_with_relief:
        marginal_relief = round(total_with_surcharge - max_payable_with_relief, 2)
        net_surcharge = round(max(0.0, gross_surcharge - marginal_relief), 2)
        return gross_surcharge, marginal_relief, net_surcharge

    return gross_surcharge, 0.0, gross_surcharge


def _calculate_regime(
    data: TaxInput,
    rules: FinancialYearRules,
    regime: str,
) -> Dict[str, Any]:
    gross_salary = (
        max(0.0, data.basic_salary)
        + max(0.0, data.da)
        + max(0.0, data.hra_received)
        + max(0.0, data.special_allowance)
        + max(0.0, data.bonus_and_variable)
        + max(0.0, data.perquisites)
    )

    if data.freelance_gross_receipts > 0:
        if data.freelance_presumptive_44ada:
            freelance_net = round(
                max(0.0, data.freelance_gross_receipts)
                * (1.0 - rules.caps["freelance_44ada_presumptive_pct"]),
                2,
            )
        else:
            freelance_net = round(
                max(0.0, data.freelance_gross_receipts - max(0.0, data.freelance_actual_expenses)),
                2,
            )
    else:
        freelance_net = 0.0

    other_income = (
        max(0.0, data.savings_interest)
        + max(0.0, data.fd_and_other_interest)
        + max(0.0, data.dividend_income)
    )
    gross_total_income = round(gross_salary + freelance_net + other_income, 2)

    basic_plus_da = max(0.0, data.basic_salary) + max(0.0, data.da)
    has_salary = gross_salary > 0

    deduction_items: Dict[str, float] = {}

    if regime == "new":
        std_ded = min(gross_salary, rules.standard_deduction_new) if has_salary else 0.0
        emp_nps_cap = basic_plus_da * rules.caps["80ccd_2_new_pct"] if basic_plus_da > 0 else data.section_80ccd2_employer_nps
        emp_nps = min(max(0.0, data.section_80ccd2_employer_nps), emp_nps_cap) if has_salary else 0.0

        deduction_items = {
            "Standard Deduction": round(std_ded, 2),
            "Employer NPS (80CCD(2))": round(emp_nps, 2),
        }
        total_deductions = round(std_ded + emp_nps, 2)
        slabs = rules.new_regime_slabs
        surcharge_tiers = rules.new_regime_surcharge
    else:
        std_ded = min(gross_salary, rules.standard_deduction_old) if has_salary else 0.0
        hra_res = calculate_hra_exemption(
            basic_salary=data.basic_salary,
            da=data.da,
            hra_received=data.hra_received,
            actual_rent_paid=data.rent_paid,
            city_type=data.city_type,
        )
        hra_exempt = hra_res.exempt_hra if has_salary else 0.0
        prof_tax = min(max(0.0, data.professional_tax), rules.caps["professional_tax_max"]) if has_salary else 0.0
        lta = max(0.0, data.lta_exemption) if has_salary else 0.0

        sec_80c = min(max(0.0, data.section_80c), rules.caps["80c"])
        sec_80ccd1b = min(max(0.0, data.section_80ccd1b_nps), rules.caps["80ccd_1b"])
        emp_nps_cap = basic_plus_da * rules.caps["80ccd_2_old_private_pct"] if basic_plus_da > 0 else data.section_80ccd2_employer_nps
        sec_80ccd2 = min(max(0.0, data.section_80ccd2_employer_nps), emp_nps_cap) if has_salary else 0.0

        self_80d_cap = (
            rules.caps["80d_self_senior"]
            if data.age_category in {"senior_60_79", "super_senior_80_plus"}
            else rules.caps["80d_self_below_60"]
        )
        parents_80d_cap = (
            rules.caps["80d_parents_senior"]
            if data.parents_senior_citizen
            else rules.caps["80d_parents_below_60"]
        )
        sec_80d = min(max(0.0, data.section_80d_self), self_80d_cap) + min(
            max(0.0, data.section_80d_parents), parents_80d_cap
        )

        sec_24b = min(max(0.0, data.section_24b_home_loan_interest), rules.caps["24b_home_loan_self_occupied"])

        if data.age_category in {"senior_60_79", "super_senior_80_plus"}:
            interest_ded = min(
                max(0.0, data.savings_interest) + max(0.0, data.fd_and_other_interest),
                rules.caps["80ttb_senior_interest"],
            )
            interest_label = "Interest Deduction (80TTB)"
        else:
            interest_ded = min(max(0.0, data.savings_interest), rules.caps["80tta_savings_interest"])
            interest_label = "Savings Interest (80TTA)"

        other_ded = max(0.0, data.other_chapter_via_deductions)

        deduction_items = {
            "Standard Deduction": round(std_ded, 2),
            "HRA Exemption (10(13A))": round(hra_exempt, 2),
            "LTA Exemption": round(lta, 2),
            "Professional Tax": round(prof_tax, 2),
            "Section 80C": round(sec_80c, 2),
            "Employee NPS (80CCD(1B))": round(sec_80ccd1b, 2),
            "Employer NPS (80CCD(2))": round(sec_80ccd2, 2),
            "Health Insurance (80D)": round(sec_80d, 2),
            "Home Loan Interest (24(b))": round(sec_24b, 2),
            interest_label: round(interest_ded, 2),
            "Other Chapter VI-A": round(other_ded, 2),
        }
        total_deductions = round(sum(deduction_items.values()), 2)
        slabs = rules.old_regime_slabs_by_age.get(
            data.age_category, rules.old_regime_slabs_by_age["below_60"]
        )
        surcharge_tiers = rules.old_regime_surcharge

    taxable_income = round(max(0.0, gross_total_income - total_deductions), 2)
    slab_tax, slab_breakdown = _compute_slab_tax(taxable_income, slabs)

    def _apply_rebate(inc: float, raw_tax: float) -> Tuple[float, float, float]:
        """Returns (tax_after_rebate, rebate_87a, marginal_relief_87a)."""
        if regime == "new":
            if inc <= rules.rebate_87a_new_limit:
                rebate = min(raw_tax, rules.rebate_87a_new_max)
                return round(max(0.0, raw_tax - rebate), 2), round(rebate, 2), 0.0
            if rules.rebate_87a_new_marginal_relief:
                excess_income = inc - rules.rebate_87a_new_limit
                if raw_tax > excess_income:
                    relief = round(raw_tax - excess_income, 2)
                    return round(excess_income, 2), 0.0, relief
            return raw_tax, 0.0, 0.0
        else:
            if inc <= rules.rebate_87a_old_limit:
                rebate = min(raw_tax, rules.rebate_87a_old_max)
                return round(max(0.0, raw_tax - rebate), 2), round(rebate, 2), 0.0
            return raw_tax, 0.0, 0.0

    tax_after_rebate, rebate_87a, marginal_relief_87a = _apply_rebate(taxable_income, slab_tax)

    gross_surcharge, surcharge_marginal_relief, net_surcharge = _compute_surcharge_with_marginal_relief(
        taxable_income=taxable_income,
        tax_after_rebate=tax_after_rebate,
        slabs=slabs,
        tiers=surcharge_tiers,
        rebate_fn=_apply_rebate,
    )

    tax_plus_surcharge = round(tax_after_rebate + net_surcharge, 2)
    cess = round(tax_plus_surcharge * rules.cess_rate, 2)
    total_tax = round(tax_plus_surcharge + cess, 0)

    total_paid = round(max(0.0, data.tds_already_paid) + max(0.0, data.advance_tax_paid), 2)
    net_payable_or_refund = round(total_tax - total_paid, 0)
    effective_tax_rate = round((total_tax / gross_total_income) * 100, 2) if gross_total_income > 0 else 0.0

    return {
        "regime": regime,
        "regime_label": "New Tax Regime (Default)" if regime == "new" else "Old Tax Regime",
        "gross_salary": round(gross_salary, 2),
        "freelance_net_income": freelance_net,
        "other_income": round(other_income, 2),
        "gross_total_income": gross_total_income,
        "deductions": deduction_items,
        "total_deductions": total_deductions,
        "taxable_income": taxable_income,
        "slab_breakdown": slab_breakdown,
        "slab_tax": slab_tax,
        "rebate_87a": rebate_87a,
        "marginal_relief_87a": marginal_relief_87a,
        "tax_after_rebate": tax_after_rebate,
        "gross_surcharge": gross_surcharge,
        "surcharge_marginal_relief": surcharge_marginal_relief,
        "net_surcharge": net_surcharge,
        "health_education_cess": cess,
        "total_tax_liability": total_tax,
        "taxes_already_paid": total_paid,
        "net_tax_payable": max(0.0, net_payable_or_refund),
        "estimated_refund": max(0.0, -net_payable_or_refund),
        "effective_tax_rate_percent": effective_tax_rate,
    }


def calculate_tax_comparison(data: TaxInput) -> Dict[str, Any]:
    """Compute both New and Old regimes deterministically and recommend the lower liability."""
    rules = get_rules(data.financial_year)
    validation_issues = validate_tax_inputs(asdict(data))

    new_res = _calculate_regime(data, rules, "new")
    old_res = _calculate_regime(data, rules, "old")

    if new_res["total_tax_liability"] <= old_res["total_tax_liability"]:
        recommended = "new"
        savings = round(old_res["total_tax_liability"] - new_res["total_tax_liability"], 0)
    else:
        recommended = "old"
        savings = round(new_res["total_tax_liability"] - old_res["total_tax_liability"], 0)

    return {
        "financial_year": rules.financial_year,
        "assessment_year": rules.assessment_year,
        "effective_from": rules.effective_from,
        "effective_to": rules.effective_to,
        "governing_act": rules.governing_act,
        "source_urls": rules.source_urls,
        "unresolved_assumptions": rules.unresolved_assumptions,
        "disclaimer": (
            "TaxSaathi provides deterministic planning estimates based on notified FY rules. "
            "Verify Form 16, AIS/TIS, and consult a qualified CA before final ITR filing."
        ),
        "validation_issues": validation_issues,
        "new_regime": new_res,
        "old_regime": old_res,
        "recommended_regime": recommended,
        "tax_savings": savings,
    }
