"""Comprehensive audit unit tests for deterministic Indian Tax Engine (FY 2026-27 & FY 2025-26)."""

import pytest

from app.tax_engine.calculator import TaxInput, calculate_tax_comparison, round_sec_288b
from app.tax_engine.hra import calculate_hra_exemption
from app.tax_engine.simulator import run_what_if_simulation
from app.tax_engine.tds import project_monthly_tds


@pytest.mark.parametrize("fy,expected_new_sec,expected_rebate_sec", [
    ("FY 2026-27", "Section 202 (Income-tax Act, 2025)", "Section 156 (Income-tax Act, 2025)"),
    ("FY 2025-26", "Section 115BAC(1A) (Income-tax Act, 1961)", "Section 87A (Income-tax Act, 1961)"),
])
def test_fy_section_references_and_12_75_lakh_zero_tax(fy, expected_new_sec, expected_rebate_sec):
    """Both FY 2026-27 (ITA 2025) and FY 2025-26 (ITA 1961 + FA 2025) grant ₹0 tax up to ₹12.75L salaried."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year=fy,
            basic_salary=700_000,
            hra_received=300_000,
            special_allowance=275_000,
        )
    )
    assert res["section_references"]["new_regime"] == expected_new_sec
    assert res["section_references"]["rebate"] == expected_rebate_sec
    new_r = res["new_regime"]
    assert new_r["taxable_income"] == 1_200_000
    assert new_r["slab_tax"] == 60_000
    assert new_r["rebate_87a"] == 60_000
    assert new_r["total_tax_liability"] == 0


@pytest.mark.parametrize("taxable,expected_slab,expected_relief,expected_total", [
    (400_000, 0, 0, 0),
    (800_000, 20_000, 0, 0),          # 87A wipes ₹20k
    (1_200_000, 60_000, 0, 0),        # 87A wipes ₹60k
    (1_200_010, 60_001.50, 59_991.50, 10),  # 10 + 4% = 10.40 -> Sec 288B rounds to ₹10
    (1_210_000, 61_500, 51_500, 10_400),
    (1_275_000, 71_250, 0, 74_100),   # Past marginal relief break-even (~₹12,70,588)
    (1_600_000, 120_000, 0, 124_800),
    (2_000_000, 200_000, 0, 208_000),
    (2_400_000, 300_000, 0, 312_000),
    (2_425_000, 307_500, 0, 319_800),
])
def test_new_regime_every_slab_and_87a_marginal_relief_boundary(
    taxable, expected_slab, expected_relief, expected_total
):
    """Cross-checked against ITD slab schedule: 0-4L-8L-12L-16L-20L-24L->24L."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            basic_salary=taxable + 75_000,
        )
    )
    new_r = res["new_regime"]
    assert new_r["taxable_income"] == taxable
    assert new_r["slab_tax"] == expected_slab
    assert new_r["marginal_relief_87a"] == expected_relief
    assert new_r["total_tax_liability"] == expected_total


def test_old_regime_slabs_age_categories_and_5l_boundary():
    """Verify Old Regime <60 (2.5L), senior 60-79 (3L), super senior 80+ (5L), and ₹5L 87A boundary."""
    at_5l = calculate_tax_comparison(TaxInput(basic_salary=550_000))  # 550k - 50k = 500k
    assert at_5l["old_regime"]["slab_tax"] == 12_500
    assert at_5l["old_regime"]["rebate_87a"] == 12_500
    assert at_5l["old_regime"]["total_tax_liability"] == 0

    above_5l = calculate_tax_comparison(TaxInput(basic_salary=551_000))  # 501k taxable -> no 87A in Old
    assert above_5l["old_regime"]["rebate_87a"] == 0
    assert above_5l["old_regime"]["slab_tax"] == 12_700
    assert above_5l["old_regime"]["total_tax_liability"] == 13_210  # 12700 * 1.04 = 13208 -> 288B = 13210

    senior = calculate_tax_comparison(
        TaxInput(age_category="senior_60_79", basic_salary=1_050_000)
    )
    # 10L taxable: 0-3L=0, 3L-5L=10k, 5L-10L=100k => 110k + 4% = 114,400
    assert senior["old_regime"]["slab_tax"] == 110_000
    assert senior["old_regime"]["total_tax_liability"] == 114_400

    super_senior = calculate_tax_comparison(
        TaxInput(age_category="super_senior_80_plus", basic_salary=1_050_000)
    )
    # 10L taxable: 0-5L=0, 5L-10L=100k => 100k + 4% = 104,000
    assert super_senior["old_regime"]["slab_tax"] == 100_000
    assert super_senior["old_regime"]["total_tax_liability"] == 104_000


def test_surcharge_thresholds_marginal_relief_and_25_vs_37_cap():
    """Verify worked example at ₹50.5L (New Regime = ₹11,75,200), ₹1.005Cr, ₹2.005Cr, and >₹5Cr caps."""
    # ₹50,50,000 taxable New Regime: tax=10,95,000; tax@50L=10,80,000; max=10,80,000+50,000=11,30,000; +4%=11,75,200
    r_50_5l = calculate_tax_comparison(TaxInput(basic_salary=5_125_000))
    assert r_50_5l["new_regime"]["net_surcharge"] == 35_000
    assert r_50_5l["new_regime"]["surcharge_marginal_relief"] == 74_500
    assert r_50_5l["new_regime"]["total_tax_liability"] == 1_175_200

    # ₹1,00,50,000 taxable -> 15% surcharge with marginal relief over ₹1Cr
    r_1cr = calculate_tax_comparison(TaxInput(basic_salary=10_125_000))
    assert r_1cr["new_regime"]["surcharge_marginal_relief"] > 0

    # ₹2,00,50,000 taxable -> 25% surcharge with marginal relief over ₹2Cr
    r_2cr = calculate_tax_comparison(TaxInput(basic_salary=20_125_000))
    assert r_2cr["new_regime"]["surcharge_marginal_relief"] > 0

    # Above ₹5 Cr: New Regime caps at 25%, Old Regime uses 37%
    high_res = calculate_tax_comparison(TaxInput(basic_salary=60_000_000))
    new_ratio = high_res["new_regime"]["net_surcharge"] / high_res["new_regime"]["tax_after_rebate"]
    old_ratio = high_res["old_regime"]["net_surcharge"] / high_res["old_regime"]["tax_after_rebate"]
    assert round(new_ratio, 2) == 0.25
    assert round(old_ratio, 2) == 0.37


def test_special_rate_capital_gains_111a_112a_not_slab_taxed_and_excluded_from_87a():
    """Verify STCG 111A (20%) and LTCG 112A (12.5% > ₹1.25L) are never slab-taxed or rebated by 87A."""
    # Case 1: Salary ₹10,75,000 (ordinary taxable ₹10L) + LTCG 112A ₹2,00,000 (₹75k taxable)
    # Total taxable = ₹10.75L <= ₹12L -> slab tax (₹40k) wiped by 87A, but LTCG tax (₹9,375) is NOT rebated!
    res = calculate_tax_comparison(
        TaxInput(
            basic_salary=1_075_000,
            ltcg_112a_gains=200_000,
        )
    )
    new_r = res["new_regime"]
    assert new_r["ordinary_taxable_income"] == 1_000_000
    assert new_r["ltcg_112a_exemption"] == 125_000
    assert new_r["ltcg_112a_taxable"] == 75_000
    assert new_r["ltcg_112a_tax"] == 9_375
    assert new_r["slab_tax"] == 40_000
    assert new_r["rebate_87a"] == 40_000
    assert new_r["tax_after_rebate"] == 9_375
    # 9375 * 1.04 = 9750
    assert new_r["total_tax_liability"] == 9_750

    # Case 2: Unexhausted basic exemption adjustment + STCG 111A @ 20%
    # Salary ₹2,75,000 (after ₹75k std ded = ₹2,00,000 ordinary taxable) -> ₹2,00,000 unexhausted under ₹4L
    # STCG 111A = ₹3,00,000 -> ₹1,00,000 taxable @ 20% = ₹20,000 (not rebated by 87A!) -> + 4% = ₹20,800
    res2 = calculate_tax_comparison(
        TaxInput(
            basic_salary=275_000,
            stcg_111a_gains=300_000,
        )
    )
    assert res2["new_regime"]["stcg_111a_taxable"] == 100_000
    assert res2["new_regime"]["stcg_111a_tax"] == 20_000
    assert res2["new_regime"]["total_tax_liability"] == 20_800

    # Case 3: Surcharge 15% cap on LTCG 112A & STCG 111A when total income > ₹2 Cr
    res3 = calculate_tax_comparison(
        TaxInput(
            basic_salary=25_075_000,  # ordinary taxable = 2.5 Cr (25% surcharge)
            stcg_111a_gains=5_000_000,  # 50L @ 20% = 10L special tax (15% surcharge cap!)
        )
    )
    # Ordinary tax on 2.5Cr = 70,80,000 -> 25% surcharge = 17,70,000
    # STCG tax on 50L = 10,00,000 -> capped 15% surcharge = 1,50,000
    # Total gross surcharge = 19,20,000
    assert res3["new_regime"]["gross_surcharge"] == 1_920_000


def test_section_44ada_eligibility_limits_50l_and_75l():
    """Verify Section 44ADA / Sec 58 limits: ₹50L base, ₹75L if cash <=5%, minimum 50% profit."""
    # Eligible at ₹65L with 0% cash (100% digital) -> 50% = ₹32.5L net
    elig_digital = calculate_tax_comparison(
        TaxInput(
            employment_type="freelancer",
            freelance_gross_receipts=6_500_000,
            freelance_presumptive_44ada=True,
            freelance_cash_receipts_pct=0.0,
        )
    )
    assert elig_digital["new_regime"]["presumptive_44ada_eligible"] is True
    assert elig_digital["new_regime"]["freelance_net_income"] == 3_250_000

    # Ineligible at ₹65L if cash = 10% (> 5%) -> warning + actual expenses used
    inelig_cash = calculate_tax_comparison(
        TaxInput(
            employment_type="freelancer",
            freelance_gross_receipts=6_500_000,
            freelance_presumptive_44ada=True,
            freelance_cash_receipts_pct=10.0,
            freelance_actual_expenses=1_000_000,
        )
    )
    assert inelig_cash["new_regime"]["presumptive_44ada_eligible"] is False
    assert inelig_cash["new_regime"]["freelance_net_income"] == 5_500_000
    assert any("44ADA" in i["message"] for i in inelig_cash["validation_issues"])

    # Ineligible above ₹75L even with 0% cash
    inelig_cap = calculate_tax_comparison(
        TaxInput(
            employment_type="freelancer",
            freelance_gross_receipts=8_000_000,
            freelance_presumptive_44ada=True,
            freelance_cash_receipts_pct=0.0,
        )
    )
    assert inelig_cap["new_regime"]["presumptive_44ada_eligible"] is False


def test_tds_exceeding_tax_liability_is_valid_refund_not_error():
    """TDS exceeding final tax liability must be allowed and treated as a potential refund."""
    res = calculate_tax_comparison(
        TaxInput(
            basic_salary=1_350_000,  # Taxable = 12.75L -> Tax = ₹74,100
            tds_already_paid=120_000,  # Exceeds ₹74,100 tax liability
        )
    )
    errors = [i for i in res["validation_issues"] if i["severity"] == "error"]
    assert errors == []
    assert res["new_regime"]["total_tax_liability"] == 74_100
    assert res["new_regime"]["net_tax_payable"] == 0
    assert res["new_regime"]["estimated_refund"] == 45_900
    assert res["new_regime"]["refund_or_payable_status"] == "refund"

    tds_proj = project_monthly_tds(
        annual_tax_liability=74_100,
        tds_deducted_ytd=120_000,
        months_completed=9,
    )
    assert tds_proj["remaining_tax_to_deduct"] == 0
    assert tds_proj["recommended_monthly_tds"] == 0
    assert tds_proj["estimated_refund"] == 45_900
    assert tds_proj["refund_or_payable_status"] == "refund"


def test_hra_exemption_and_govt_nps_old_regime_and_288b_rounding():
    metro = calculate_hra_exemption(
        basic_salary=900_000, da=0, hra_received=450_000, actual_rent_paid=360_000, city_type="metro"
    )
    assert metro.exempt_hra == 270_000

    # Government employee gets 14% 80CCD(2) in Old Regime vs 10% for private employee
    govt = calculate_tax_comparison(
        TaxInput(basic_salary=1_000_000, section_80ccd2_employer_nps=140_000, is_govt_employee=True)
    )
    priv = calculate_tax_comparison(
        TaxInput(basic_salary=1_000_000, section_80ccd2_employer_nps=140_000, is_govt_employee=False)
    )
    assert govt["old_regime"]["deductions"]["Employer NPS (80CCD(2) / Sec 124)"] == 140_000
    assert priv["old_regime"]["deductions"]["Employer NPS (80CCD(2) / Sec 124)"] == 100_000

    # Section 288B rounding
    assert round_sec_288b(45_623.75) == 45_620.0
    assert round_sec_288b(12_486.20) == 12_490.0
    assert round_sec_288b(89_305.00) == 89_310.0


def test_what_if_simulation():
    base = TaxInput(basic_salary=1_200_000, hra_received=400_000, special_allowance=250_000)
    sim = run_what_if_simulation(base, extra_employer_nps_80ccd2=100_000)
    assert sim["new_regime_delta"] > 0
