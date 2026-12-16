"""Verified Indian Income Tax Rules for FY 2025-26 (AY 2026-27) for historical comparison."""

from app.tax_engine.rules.fy_2026_27 import FinancialYearRules, SurchargeTier, TaxSlab

FY_2025_26_RULES = FinancialYearRules(
    financial_year="FY 2025-26",
    assessment_year="AY 2026-27",
    effective_from="2025-04-01",
    effective_to="2026-03-31",
    governing_act="Income-tax Act, 1961 (as amended by Finance Act, 2025)",
    source_urls=[
        "https://www.incometax.gov.in/iec/foportal/",
        "https://incometaxindia.gov.in/",
        "https://www.indiabudget.gov.in/",
    ],
    new_regime_slabs=[
        TaxSlab(0, 400_000, 0.00),
        TaxSlab(400_000, 800_000, 0.05),
        TaxSlab(800_000, 1_200_000, 0.10),
        TaxSlab(1_200_000, 1_600_000, 0.15),
        TaxSlab(1_600_000, 2_000_000, 0.20),
        TaxSlab(2_000_000, 2_400_000, 0.25),
        TaxSlab(2_400_000, None, 0.30),
    ],
    old_regime_slabs_by_age={
        "below_60": [
            TaxSlab(0, 250_000, 0.00),
            TaxSlab(250_000, 500_000, 0.05),
            TaxSlab(500_000, 1_000_000, 0.20),
            TaxSlab(1_000_000, None, 0.30),
        ],
        "senior_60_79": [
            TaxSlab(0, 300_000, 0.00),
            TaxSlab(300_000, 500_000, 0.05),
            TaxSlab(500_000, 1_000_000, 0.20),
            TaxSlab(1_000_000, None, 0.30),
        ],
        "super_senior_80_plus": [
            TaxSlab(0, 500_000, 0.00),
            TaxSlab(500_000, 1_000_000, 0.20),
            TaxSlab(1_000_000, None, 0.30),
        ],
    },
    standard_deduction_new=75_000.0,
    standard_deduction_old=50_000.0,
    rebate_87a_new_limit=1_200_000.0,
    rebate_87a_new_max=60_000.0,
    rebate_87a_new_marginal_relief=True,
    rebate_87a_old_limit=500_000.0,
    rebate_87a_old_max=12_500.0,
    cess_rate=0.04,
    new_regime_surcharge=[
        SurchargeTier(5_000_000, 0.10),
        SurchargeTier(10_000_000, 0.15),
        SurchargeTier(20_000_000, 0.25),
    ],
    old_regime_surcharge=[
        SurchargeTier(5_000_000, 0.10),
        SurchargeTier(10_000_000, 0.15),
        SurchargeTier(20_000_000, 0.25),
        SurchargeTier(50_000_000, 0.37),
    ],
    caps={
        "80c": 150_000.0,
        "80ccd_1b": 50_000.0,
        "80ccd_2_new_pct": 0.14,
        "80ccd_2_old_private_pct": 0.10,
        "80d_self_below_60": 25_000.0,
        "80d_self_senior": 50_000.0,
        "80d_parents_below_60": 25_000.0,
        "80d_parents_senior": 50_000.0,
        "24b_home_loan_self_occupied": 200_000.0,
        "80tta_savings_interest": 10_000.0,
        "80ttb_senior_interest": 50_000.0,
        "professional_tax_max": 2_500.0,
        "freelance_44ada_presumptive_pct": 0.50,
    },
    unresolved_assumptions=[
        "Calculations assume resident individual status for Section 87A rebate eligibility.",
        "Special-rate capital gains are excluded from Section 87A rebate.",
        "Estimates are for planning only and do not constitute formal tax advice.",
    ],
)
