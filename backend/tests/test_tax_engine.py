"""Unit tests for deterministic Indian Tax Engine (FY 2026-27 & FY 2025-26)."""

import pytest

from app.tax_engine.calculator import TaxInput, calculate_tax_comparison
from app.tax_engine.hra import calculate_hra_exemption
from app.tax_engine.simulator import run_what_if_simulation
from app.tax_engine.tds import project_monthly_tds


def test_new_regime_zero_tax_up_to_12_75_lakh_salaried():
    """Official FY 2026-27 rule: ₹12,75,000 gross salary - ₹75,000 std ded = ₹12,00,000 -> ₹0 tax via 87A."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            basic_salary=700_000,
            hra_received=300_000,
            special_allowance=275_000,
        )
    )
    new_r = res["new_regime"]
    assert new_r["gross_total_income"] == 1_275_000
    assert new_r["total_deductions"] == 75_000
    assert new_r["taxable_income"] == 1_200_000
    assert new_r["slab_tax"] == 60_000
    assert new_r["rebate_87a"] == 60_000
    assert new_r["total_tax_liability"] == 0


def test_new_regime_87a_marginal_relief_above_12_lakh():
    """Taxable ₹12,10,000 -> Slab tax ₹61,500; marginal relief caps pre-cess tax at ₹10,000 -> ₹10,400 with 4% cess."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            basic_salary=1_285_000,
        )
    )
    new_r = res["new_regime"]
    assert new_r["taxable_income"] == 1_210_000
    assert new_r["slab_tax"] == 61_500
    assert new_r["marginal_relief_87a"] == 51_500
    assert new_r["tax_after_rebate"] == 10_000
    assert new_r["health_education_cess"] == 400
    assert new_r["total_tax_liability"] == 10_400


def test_new_regime_25_lakh_worked_example():
    """Gross ₹25,00,000 -> Taxable ₹24,25,000 -> Slab tax ₹3,07,500 + 4% cess ₹12,300 = ₹3,19,800."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            basic_salary=1_500_000,
            hra_received=500_000,
            special_allowance=500_000,
        )
    )
    new_r = res["new_regime"]
    assert new_r["taxable_income"] == 2_425_000
    assert new_r["slab_tax"] == 307_500
    assert new_r["health_education_cess"] == 12_300
    assert new_r["total_tax_liability"] == 319_800


def test_old_regime_beats_new_regime_when_deductions_are_high():
    """With full HRA, 80C, 80D, NPS, and Home Loan Interest on ₹15L salary, Old Regime wins."""
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            city_type="metro",
            basic_salary=800_000,
            hra_received=400_000,
            special_allowance=300_000,
            rent_paid=360_000,  # Exempt HRA = min(400k, 400k, 360k - 80k = 280k) = 280k
            section_80c=150_000,
            section_80ccd1b_nps=50_000,
            section_80d_self=25_000,
            section_24b_home_loan_interest=200_000,
        )
    )
    assert res["recommended_regime"] == "old"
    assert res["old_regime"]["total_tax_liability"] < res["new_regime"]["total_tax_liability"]


def test_surcharge_cap_and_marginal_relief():
    """Verify New Regime surcharge is capped at 25% above ₹5 Cr while Old Regime uses 37%, and marginal relief applies at ₹50.5L."""
    # Marginal relief check just above ₹50L taxable (50L + 75k std ded + 50k extra = 51.25L gross -> 50.5L taxable)
    mr_res = calculate_tax_comparison(
        TaxInput(financial_year="FY 2026-27", basic_salary=5_125_000)
    )
    assert mr_res["new_regime"]["surcharge_marginal_relief"] > 0

    # Above ₹5 Cr: New Regime caps surcharge at 25%, Old Regime at 37%
    high_res = calculate_tax_comparison(
        TaxInput(financial_year="FY 2026-27", basic_salary=60_000_000)
    )
    new_surcharge_ratio = high_res["new_regime"]["net_surcharge"] / high_res["new_regime"]["tax_after_rebate"]
    old_surcharge_ratio = high_res["old_regime"]["net_surcharge"] / high_res["old_regime"]["tax_after_rebate"]
    assert round(new_surcharge_ratio, 2) == 0.25
    assert round(old_surcharge_ratio, 2) == 0.37


def test_hra_exemption_metro_and_non_metro():
    metro = calculate_hra_exemption(
        basic_salary=900_000, da=0, hra_received=450_000, actual_rent_paid=360_000, city_type="metro"
    )
    # min(450k, 450k, 360k - 90k = 270k) = 270k
    assert metro.exempt_hra == 270_000
    assert metro.taxable_hra == 180_000

    non_metro = calculate_hra_exemption(
        basic_salary=900_000, da=0, hra_received=450_000, actual_rent_paid=500_000, city_type="non_metro"
    )
    # min(450k, 360k (40%), 410k) = 360k
    assert non_metro.exempt_hra == 360_000


def test_freelancer_44ada_presumptive_income():
    res = calculate_tax_comparison(
        TaxInput(
            financial_year="FY 2026-27",
            employment_type="freelancer",
            freelance_gross_receipts=2_000_000,
            freelance_presumptive_44ada=True,
        )
    )
    # 50% of 20L = 10L taxable -> New Regime 87A rebate makes tax ₹0
    assert res["new_regime"]["freelance_net_income"] == 1_000_000
    assert res["new_regime"]["total_tax_liability"] == 0


def test_what_if_simulation_and_tds_projection():
    base = TaxInput(basic_salary=1_200_000, hra_received=400_000, special_allowance=250_000)
    sim = run_what_if_simulation(base, extra_employer_nps_80ccd2=100_000)
    assert sim["new_regime_delta"] > 0

    tds = project_monthly_tds(annual_tax_liability=240_000, tds_deducted_ytd=180_000, months_completed=9)
    assert tds["remaining_tax_to_deduct"] == 60_000
    assert tds["recommended_monthly_tds"] == 20_000
    assert len(tds["schedule"]) == 12
