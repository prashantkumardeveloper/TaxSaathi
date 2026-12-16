"""Verified Indian Income Tax Rules for FY 2026-27 (AY 2027-28).

Governing legislation: Income-tax Act, 2025 (effective 1 April 2026) & Finance Act, 2026.
All rates, thresholds, section citations, effective dates, and official sources are
maintained here so tax computation remains deterministic and auditable.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class TaxSlab:
    lower_limit: float  # inclusive lower bound (0 for first slab)
    upper_limit: Optional[float]  # None means unbounded
    rate: float  # decimal rate e.g. 0.05 for 5%


@dataclass(frozen=True)
class SurchargeTier:
    threshold: float
    rate: float


@dataclass(frozen=True)
class FinancialYearRules:
    financial_year: str
    assessment_year: str
    effective_from: str
    effective_to: str
    governing_act: str
    source_urls: List[str]
    new_regime_slabs: List[TaxSlab]
    old_regime_slabs_by_age: Dict[str, List[TaxSlab]]
    standard_deduction_new: float
    standard_deduction_old: float
    rebate_87a_new_limit: float
    rebate_87a_new_max: float
    rebate_87a_new_marginal_relief: bool
    rebate_87a_old_limit: float
    rebate_87a_old_max: float
    cess_rate: float
    new_regime_surcharge: List[SurchargeTier]
    old_regime_surcharge: List[SurchargeTier]
    caps: Dict[str, float]
    section_references: Dict[str, str] = field(default_factory=dict)
    unresolved_assumptions: List[str] = field(default_factory=list)


FY_2026_27_RULES = FinancialYearRules(
    financial_year="FY 2026-27",
    assessment_year="AY 2027-28",
    effective_from="2026-04-01",
    effective_to="2027-03-31",
    governing_act="Income-tax Act, 2025 & Finance Act, 2026 (Section 202 New Regime Default)",
    source_urls=[
        "https://www.incometax.gov.in/iec/foportal/",
        "https://incometaxindia.gov.in/",
        "https://www.indiabudget.gov.in/",
        "https://www.pib.gov.in/",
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
        SurchargeTier(20_000_000, 0.25),  # Capped at 25% under New Regime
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
        "80ccd_2_new_pct": 0.14,  # 14% of Basic + DA under New Regime (all employers)
        "80ccd_2_old_private_pct": 0.10,  # 10% for private sector under Old Regime
        "80ccd_2_old_govt_pct": 0.14,  # 14% for Central/State Govt under Old Regime
        "80d_self_below_60": 25_000.0,
        "80d_self_senior": 50_000.0,
        "80d_parents_below_60": 25_000.0,
        "80d_parents_senior": 50_000.0,
        "24b_home_loan_self_occupied": 200_000.0,
        "80tta_savings_interest": 10_000.0,
        "80ttb_senior_interest": 50_000.0,
        "professional_tax_max": 2_500.0,
        "freelance_44ada_presumptive_pct": 0.50,
        "44ada_base_limit": 5_000_000.0,
        "44ada_digital_limit": 7_500_000.0,
        "44ada_max_cash_pct": 5.0,
        "stcg_111a_rate": 0.20,
        "ltcg_112a_rate": 0.125,
        "ltcg_112a_exemption": 125_000.0,
        "capital_gains_dividend_surcharge_cap": 0.15,
    },
    section_references={
        "new_regime": "Section 202 (Income-tax Act, 2025)",
        "rebate": "Section 156 (Income-tax Act, 2025)",
        "standard_deduction": "Section 19 (Income-tax Act, 2025)",
        "hra_exemption": "Section 11 / Schedule III (Income-tax Act, 2025)",
        "deduction_80c": "Section 123 / Schedule XV (Income-tax Act, 2025)",
        "nps": "Section 124 (Income-tax Act, 2025)",
        "health_insurance": "Section 126 (Income-tax Act, 2025)",
        "home_loan_interest": "Section 22 (Income-tax Act, 2025)",
        "savings_senior_interest": "Section 153 (Income-tax Act, 2025)",
        "presumptive_profession": "Section 58 (Income-tax Act, 2025)",
        "stcg_equity": "Section 196 (Income-tax Act, 2025)",
        "ltcg_equity": "Section 198 (Income-tax Act, 2025)",
        "rounding_tax": "Nearest ₹10 rounding (Section 288B equivalent)",
    },
    unresolved_assumptions=[
        "Calculations assume resident individual status for Section 156 (erstwhile Section 87A) rebate and unexhausted basic exemption adjustment.",
        "Special-rate capital gains (Section 196 / 111A STCG at 20% and Section 198 / 112A LTCG at 12.5% above ₹1,25,000) are taxed separately and excluded from Section 156 / 87A rebate.",
        "Surcharge on STCG (Sec 196), LTCG (Sec 198), and Dividend income is capped at 15%.",
        "Presumptive profession income (Section 58 / 44ADA) requires notified profession status, ≥50% declared profit, and receipts ≤₹50L (or ≤₹75L if cash receipts ≤5%).",
        "Estimates are for planning only and do not constitute formal legal or chartered accountancy tax advice.",
    ],
)
