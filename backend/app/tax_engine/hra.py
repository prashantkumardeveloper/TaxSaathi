"""Deterministic HRA Exemption Calculator under Section 10(13A) / Rule 2A."""

from dataclasses import dataclass


@dataclass(frozen=True)
class HRACalculationResult:
    basic_plus_da: float
    hra_received: float
    actual_rent_paid: float
    city_type: str  # metro | non_metro
    metro_percent: float
    rule_actual_hra: float
    rule_percent_of_salary: float
    rule_rent_minus_10_pct: float
    exempt_hra: float
    taxable_hra: float
    limiting_factor: str


def calculate_hra_exemption(
    basic_salary: float,
    da: float,
    hra_received: float,
    actual_rent_paid: float,
    city_type: str = "metro",
) -> HRACalculationResult:
    """Compute statutory HRA exemption deterministically."""
    basic_plus_da = max(0.0, basic_salary) + max(0.0, da)
    hra_received = max(0.0, hra_received)
    actual_rent_paid = max(0.0, actual_rent_paid)

    is_metro = city_type.lower() == "metro"
    metro_percent = 0.50 if is_metro else 0.40

    rule_1 = round(hra_received, 2)
    rule_2 = round(basic_plus_da * metro_percent, 2)
    rule_3 = round(max(0.0, actual_rent_paid - (0.10 * basic_plus_da)), 2)

    candidates = {
        "Actual HRA Received": rule_1,
        f"{int(metro_percent * 100)}% of (Basic + DA)": rule_2,
        "Rent Paid minus 10% of (Basic + DA)": rule_3,
    }
    limiting_factor = min(candidates, key=lambda k: candidates[k])
    exempt_hra = round(min(rule_1, rule_2, rule_3), 2)
    taxable_hra = round(max(0.0, hra_received - exempt_hra), 2)

    return HRACalculationResult(
        basic_plus_da=round(basic_plus_da, 2),
        hra_received=round(hra_received, 2),
        actual_rent_paid=round(actual_rent_paid, 2),
        city_type="metro" if is_metro else "non_metro",
        metro_percent=metro_percent,
        rule_actual_hra=rule_1,
        rule_percent_of_salary=rule_2,
        rule_rent_minus_10_pct=rule_3,
        exempt_hra=exempt_hra,
        taxable_hra=taxable_hra,
        limiting_factor=limiting_factor,
    )
