"""Deterministic Indian Income Tax Calculator (Old & New Regimes).

AI never decides final tax values. Every rupee is computed from verified rules
in `app.tax_engine.rules` with full slab, special-rate capital gains, rebate,
surcharge (including 15% cap on equity CG & dividends), marginal relief,
Section 288B rounding, and cess transparency.
"""

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from app.tax_engine.hra import calculate_hra_exemption
from app.tax_engine.registry import get_rules
from app.tax_engine.rules.fy_2026_27 import FinancialYearRules, SurchargeTier, TaxSlab
from app.tax_engine.validator import evaluate_44ada_eligibility, validate_tax_inputs


def round_sec_288b(amount: float) -> float:
    """Round final tax payable or refundable to the nearest multiple of ₹10 (Sec 288B).

    Paise are ignored; if the units digit of whole rupees is 5 or more, round up,
    otherwise round down.
    """
    if amount <= 0:
        return 0.0
    whole = math.floor(amount)
    remainder = whole % 10
    if remainder >= 5:
        return float(whole + (10 - remainder))
    return float(whole - remainder)


@dataclass
class TaxInput:
    financial_year: str = "FY 2026-27"
    age_category: str = "below_60"  # below_60 | senior_60_79 | super_senior_80_plus
    city_type: str = "metro"  # metro | non_metro
    employment_type: str = "salaried"  # salaried | freelancer | both
    is_govt_employee: bool = False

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
    freelance_cash_receipts_pct: float = 0.0
    freelance_declared_profit_pct: float = 50.0
    freelance_actual_expenses: float = 0.0

    # Special-Rate Capital Gains (Not taxed at ordinary slab rates)
    stcg_111a_gains: float = 0.0  # Listed equity / equity MF STCG (Sec 111A / Sec 196 @ 20%)
    ltcg_112a_gains: float = 0.0  # Listed equity / equity MF LTCG (Sec 112A / Sec 198 @ 12.5% > ₹1.25L)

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


def _compute_surcharge_split(
    total_taxable_income: float,
    ordinary_taxable_income: float,
    ordinary_taxable_excl_div_cg: float,
    special_cg_taxable: float,
    ordinary_tax_after_rebate: float,
    special_cg_tax: float,
    dividend_tax_portion: float,
    slabs: List[TaxSlab],
    tiers: List[SurchargeTier],
    rebate_fn,
    cg_div_surcharge_cap: float = 0.15,
) -> Tuple[float, float, float]:
    """Compute surcharge with 15% cap on CG (111A/112A) & dividends and marginal relief."""
    total_tax_after_rebate = round(ordinary_tax_after_rebate + special_cg_tax, 2)
    if total_tax_after_rebate <= 0 or not tiers:
        return 0.0, 0.0, 0.0

    applicable_tier: Optional[SurchargeTier] = None
    for tier in tiers:
        if total_taxable_income > tier.threshold:
            applicable_tier = tier

    if applicable_tier is None:
        return 0.0, 0.0, 0.0

    # Statutory rule: if income excluding CG(111A/112A) & dividend <= ₹2 Cr,
    # surcharge rate even on remaining income is capped at 15%.
    capped_portion = round(special_cg_tax + min(ordinary_tax_after_rebate, dividend_tax_portion), 2)
    uncapped_portion = round(max(0.0, total_tax_after_rebate - capped_portion), 2)

    capped_rate = min(applicable_tier.rate, cg_div_surcharge_cap)
    if applicable_tier.rate > cg_div_surcharge_cap and ordinary_taxable_excl_div_cg <= 20_000_000:
        uncapped_rate = cg_div_surcharge_cap
    else:
        uncapped_rate = applicable_tier.rate

    gross_surcharge = round(
        (capped_portion * capped_rate) + (uncapped_portion * uncapped_rate),
        2,
    )
    total_with_surcharge = total_tax_after_rebate + gross_surcharge

    # Marginal relief against threshold T
    threshold = applicable_tier.threshold
    prev_rate = 0.0
    for tier in tiers:
        if tier.threshold < threshold:
            prev_rate = tier.rate

    ratio_ord = (ordinary_taxable_income / total_taxable_income) if total_taxable_income > 0 else 1.0
    ord_at_t = round(threshold * ratio_ord, 2)
    cg_at_t = round(threshold - ord_at_t, 2)
    tax_ord_at_t, _ = _compute_slab_tax(ord_at_t, slabs)
    tax_ord_at_t_rebated = rebate_fn(threshold, tax_ord_at_t, 0.0)[0]
    cg_eff_rate = (special_cg_tax / special_cg_taxable) if special_cg_taxable > 0 else 0.0
    tax_cg_at_t = round(cg_at_t * cg_eff_rate, 2)

    prev_capped_rate = min(prev_rate, cg_div_surcharge_cap)
    prev_uncapped_rate = cg_div_surcharge_cap if (prev_rate > cg_div_surcharge_cap and ordinary_taxable_excl_div_cg <= 20_000_000) else prev_rate
    total_at_threshold = (
        (tax_ord_at_t_rebated * (1.0 + prev_uncapped_rate))
        + (tax_cg_at_t * (1.0 + prev_capped_rate))
    )

    max_payable_with_relief = total_at_threshold + (total_taxable_income - threshold)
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

    freelance_gross = max(0.0, data.freelance_gross_receipts)
    elig_44ada = evaluate_44ada_eligibility(
        gross_receipts=freelance_gross,
        cash_receipts_pct=data.freelance_cash_receipts_pct,
        declared_profit_pct=data.freelance_declared_profit_pct,
        presumptive_enabled=data.freelance_presumptive_44ada,
    )

    if freelance_gross > 0:
        if data.freelance_presumptive_44ada and elig_44ada["eligible"]:
            effective_profit_pct = max(50.0, float(data.freelance_declared_profit_pct or 50.0)) / 100.0
            freelance_net = round(freelance_gross * effective_profit_pct, 2)
        else:
            freelance_net = round(
                max(0.0, freelance_gross - max(0.0, data.freelance_actual_expenses)),
                2,
            )
    else:
        freelance_net = 0.0

    other_income = (
        max(0.0, data.savings_interest)
        + max(0.0, data.fd_and_other_interest)
        + max(0.0, data.dividend_income)
    )
    ordinary_gross_income = round(gross_salary + freelance_net + other_income, 2)

    stcg_111a_gross = max(0.0, data.stcg_111a_gains)
    ltcg_112a_gross = max(0.0, data.ltcg_112a_gains)
    ltcg_112a_exemption = min(ltcg_112a_gross, rules.caps["ltcg_112a_exemption"])
    ltcg_112a_after_exemption = round(max(0.0, ltcg_112a_gross - ltcg_112a_exemption), 2)

    gross_total_income = round(ordinary_gross_income + stcg_111a_gross + ltcg_112a_gross, 2)

    basic_plus_da = max(0.0, data.basic_salary) + max(0.0, data.da)
    has_salary = gross_salary > 0

    deduction_items: Dict[str, float] = {}

    if regime == "new":
        std_ded = min(gross_salary, rules.standard_deduction_new) if has_salary else 0.0
        emp_nps_cap = (
            basic_plus_da * rules.caps["80ccd_2_new_pct"]
            if basic_plus_da > 0
            else data.section_80ccd2_employer_nps
        )
        emp_nps = min(max(0.0, data.section_80ccd2_employer_nps), emp_nps_cap) if has_salary else 0.0

        deduction_items = {
            "Standard Deduction": round(std_ded, 2),
            "Employer NPS (80CCD(2) / Sec 124)": round(emp_nps, 2),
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
        old_emp_nps_pct = (
            rules.caps["80ccd_2_old_govt_pct"]
            if data.is_govt_employee
            else rules.caps["80ccd_2_old_private_pct"]
        )
        emp_nps_cap = basic_plus_da * old_emp_nps_pct if basic_plus_da > 0 else data.section_80ccd2_employer_nps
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
            interest_label = "Interest Deduction (80TTB / Sec 153)"
        else:
            interest_ded = min(max(0.0, data.savings_interest), rules.caps["80tta_savings_interest"])
            interest_label = "Savings Interest (80TTA / Sec 153)"

        other_ded = max(0.0, data.other_chapter_via_deductions)

        deduction_items = {
            "Standard Deduction": round(std_ded, 2),
            "HRA Exemption": round(hra_exempt, 2),
            "LTA Exemption": round(lta, 2),
            "Professional Tax": round(prof_tax, 2),
            "Section 80C / Sec 123": round(sec_80c, 2),
            "Employee NPS (80CCD(1B) / Sec 124)": round(sec_80ccd1b, 2),
            "Employer NPS (80CCD(2) / Sec 124)": round(sec_80ccd2, 2),
            "Health Insurance (80D / Sec 126)": round(sec_80d, 2),
            "Home Loan Interest (24(b) / Sec 22)": round(sec_24b, 2),
            interest_label: round(interest_ded, 2),
            "Other Chapter VI-A": round(other_ded, 2),
        }
        total_deductions = round(sum(deduction_items.values()), 2)
        slabs = rules.old_regime_slabs_by_age.get(
            data.age_category, rules.old_regime_slabs_by_age["below_60"]
        )
        surcharge_tiers = rules.old_regime_surcharge

    # Chapter VI-A & Std Deduction cannot reduce special-rate capital gains (Sec 111A / 112A).
    ordinary_taxable_income = round(max(0.0, ordinary_gross_income - total_deductions), 2)

    # Unexhausted basic exemption adjustment for resident individuals against STCG 111A & LTCG 112A
    basic_exemption = slabs[0].upper_limit or 0.0
    unexhausted_exemption = max(0.0, basic_exemption - ordinary_taxable_income)

    stcg_111a_taxable = round(max(0.0, stcg_111a_gross - unexhausted_exemption), 2)
    remaining_unexhausted = max(0.0, unexhausted_exemption - stcg_111a_gross)
    ltcg_112a_taxable = round(max(0.0, ltcg_112a_after_exemption - remaining_unexhausted), 2)

    taxable_income = round(ordinary_taxable_income + stcg_111a_taxable + ltcg_112a_taxable, 2)

    # 1) Slab tax strictly on ordinary income (NOT special-rate capital gains)
    slab_tax, slab_breakdown = _compute_slab_tax(ordinary_taxable_income, slabs)

    # 2) Special-rate tax strictly on 111A/196 & 112A/198 capital gains
    stcg_111a_tax = round(stcg_111a_taxable * rules.caps["stcg_111a_rate"], 2)
    ltcg_112a_tax = round(ltcg_112a_taxable * rules.caps["ltcg_112a_rate"], 2)
    special_rate_tax = round(stcg_111a_tax + ltcg_112a_tax, 2)

    def _apply_rebate(total_inc: float, raw_slab_tax: float, sp_tax: float) -> Tuple[float, float, float]:
        """Apply Section 87A / Section 156 rebate ONLY to ordinary slab-rate tax.

        Special-rate capital gains tax (111A/196 & 112A/198) is never rebated.
        """
        if regime == "new":
            if total_inc <= rules.rebate_87a_new_limit:
                rebate = min(raw_slab_tax, rules.rebate_87a_new_max)
                return round(max(0.0, raw_slab_tax - rebate), 2), round(rebate, 2), 0.0
            if rules.rebate_87a_new_marginal_relief:
                excess_income = total_inc - rules.rebate_87a_new_limit
                # Total tax before relief cannot exceed excess over ₹12L + any non-rebatable special tax floor
                combined_before = raw_slab_tax + sp_tax
                allowed_ordinary = max(0.0, excess_income - sp_tax)
                if combined_before > excess_income and raw_slab_tax > allowed_ordinary:
                    relief = round(raw_slab_tax - allowed_ordinary, 2)
                    return round(allowed_ordinary, 2), 0.0, relief
            return raw_slab_tax, 0.0, 0.0
        else:
            if total_inc <= rules.rebate_87a_old_limit:
                rebate = min(raw_slab_tax, rules.rebate_87a_old_max)
                return round(max(0.0, raw_slab_tax - rebate), 2), round(rebate, 2), 0.0
            return raw_slab_tax, 0.0, 0.0

    ordinary_tax_after_rebate, rebate_87a, marginal_relief_87a = _apply_rebate(
        taxable_income, slab_tax, special_rate_tax
    )
    tax_after_rebate = round(ordinary_tax_after_rebate + special_rate_tax, 2)

    # Portion of ordinary tax attributable to dividends (eligible for 15% surcharge cap)
    if ordinary_taxable_income > 0 and data.dividend_income > 0:
        div_ratio = min(1.0, max(0.0, data.dividend_income) / ordinary_taxable_income)
        dividend_tax_portion = round(ordinary_tax_after_rebate * div_ratio, 2)
    else:
        dividend_tax_portion = 0.0

    ordinary_excl_div = max(0.0, ordinary_taxable_income - max(0.0, data.dividend_income))
    gross_surcharge, surcharge_marginal_relief, net_surcharge = _compute_surcharge_split(
        total_taxable_income=taxable_income,
        ordinary_taxable_income=ordinary_taxable_income,
        ordinary_taxable_excl_div_cg=ordinary_excl_div,
        special_cg_taxable=round(stcg_111a_taxable + ltcg_112a_taxable, 2),
        ordinary_tax_after_rebate=ordinary_tax_after_rebate,
        special_cg_tax=special_rate_tax,
        dividend_tax_portion=dividend_tax_portion,
        slabs=slabs,
        tiers=surcharge_tiers,
        rebate_fn=_apply_rebate,
        cg_div_surcharge_cap=rules.caps["capital_gains_dividend_surcharge_cap"],
    )

    tax_plus_surcharge = round(tax_after_rebate + net_surcharge, 2)
    cess = round(tax_plus_surcharge * rules.cess_rate, 2)
    exact_total_tax = round(tax_plus_surcharge + cess, 2)
    total_tax = round_sec_288b(exact_total_tax)

    total_paid = round(max(0.0, data.tds_already_paid) + max(0.0, data.advance_tax_paid), 2)
    net_diff = total_tax - total_paid
    net_tax_payable = round_sec_288b(net_diff) if net_diff > 0 else 0.0
    estimated_refund = round_sec_288b(-net_diff) if net_diff < 0 else 0.0
    effective_tax_rate = round((total_tax / gross_total_income) * 100, 2) if gross_total_income > 0 else 0.0

    return {
        "regime": regime,
        "regime_label": "New Tax Regime (Default)" if regime == "new" else "Old Tax Regime",
        "gross_salary": round(gross_salary, 2),
        "freelance_net_income": freelance_net,
        "presumptive_44ada_eligible": bool(elig_44ada["eligible"]) if freelance_gross > 0 else None,
        "other_income": round(other_income, 2),
        "stcg_111a_gross": round(stcg_111a_gross, 2),
        "stcg_111a_taxable": stcg_111a_taxable,
        "stcg_111a_tax": stcg_111a_tax,
        "ltcg_112a_gross": round(ltcg_112a_gross, 2),
        "ltcg_112a_exemption": round(ltcg_112a_exemption, 2),
        "ltcg_112a_taxable": ltcg_112a_taxable,
        "ltcg_112a_tax": ltcg_112a_tax,
        "special_rate_tax": special_rate_tax,
        "gross_total_income": gross_total_income,
        "deductions": deduction_items,
        "total_deductions": total_deductions,
        "ordinary_taxable_income": ordinary_taxable_income,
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
        "exact_total_tax_liability": exact_total_tax,
        "total_tax_liability": total_tax,
        "taxes_already_paid": total_paid,
        "net_tax_payable": net_tax_payable,
        "estimated_refund": estimated_refund,
        "refund_or_payable_status": (
            "refund" if estimated_refund > 0 else ("payable" if net_tax_payable > 0 else "settled")
        ),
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

    best_res = new_res if recommended == "new" else old_res
    if best_res["estimated_refund"] > 0:
        validation_issues.append(
            {
                "severity": "info",
                "field": "tds_already_paid",
                "message": (
                    f"TDS & advance tax paid (₹{best_res['taxes_already_paid']:,.0f}) exceeds estimated tax liability "
                    f"(₹{best_res['total_tax_liability']:,.0f}); eligible for an estimated refund of "
                    f"₹{best_res['estimated_refund']:,.0f}."
                ),
            }
        )

    return {
        "financial_year": rules.financial_year,
        "assessment_year": rules.assessment_year,
        "effective_from": rules.effective_from,
        "effective_to": rules.effective_to,
        "governing_act": rules.governing_act,
        "section_references": rules.section_references,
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
