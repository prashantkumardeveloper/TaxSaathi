"""Financial Year Tax Rule Registry."""

from typing import Dict, List
from app.tax_engine.rules.fy_2025_26 import FY_2025_26_RULES
from app.tax_engine.rules.fy_2026_27 import FY_2026_27_RULES, FinancialYearRules

RULES_REGISTRY: Dict[str, FinancialYearRules] = {
    "FY 2026-27": FY_2026_27_RULES,
    "FY 2025-26": FY_2025_26_RULES,
}


def get_rules(financial_year: str = "FY 2026-27") -> FinancialYearRules:
    if financial_year not in RULES_REGISTRY:
        supported = ", ".join(RULES_REGISTRY.keys())
        raise ValueError(f"Unsupported financial year '{financial_year}'. Supported: {supported}")
    return RULES_REGISTRY[financial_year]


def list_supported_years() -> List[str]:
    return list(RULES_REGISTRY.keys())
