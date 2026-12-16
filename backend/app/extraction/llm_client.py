"""Configurable AI Structured Extraction client with zero-key deterministic demo mode."""

import json
import re
from typing import Any, Dict, Tuple

import httpx

from app.core.config import get_settings

EXTRACTION_JSON_SCHEMA = {
    "employer_name": "string",
    "financial_year": "string (e.g. FY 2026-27)",
    "document_type": "form16 | payslip",
    "pay_period": "string (e.g. Annual or December 2026)",
    "basic_salary": "number",
    "da": "number",
    "hra_received": "number",
    "special_allowance": "number",
    "bonus_and_variable": "number",
    "perquisites": "number",
    "gross_salary": "number",
    "professional_tax": "number",
    "section_80c": "number",
    "section_80d_self": "number",
    "section_80ccd1b_nps": "number",
    "section_80ccd2_employer_nps": "number",
    "tds_deducted": "number",
    "rent_paid": "number",
}

_NUMBER_RE = r"(?:INR|Rs\.?|₹)?\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)"


def _parse_amount(pattern: str, text: str) -> Tuple[float, float]:
    """Return (amount, confidence) from regex match."""
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    if not match:
        return 0.0, 0.35
    raw = match.group(1).replace(",", "")
    try:
        return round(float(raw), 2), 0.92
    except ValueError:
        return 0.0, 0.3


def deterministic_regex_extract(raw_text: str, doc_type: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
    """Deterministic parser used in demo mode or as fallback when no AI API key is configured."""
    fields: Dict[str, Any] = {}
    conf: Dict[str, float] = {}

    employer_match = re.search(
        r"(?:Employer(?:\s+Name)?|Company(?:\s+Name)?|Deductor)\s*[:\-]\s*([^\n\r]{3,80})",
        raw_text,
        flags=re.IGNORECASE,
    )
    if employer_match:
        fields["employer_name"] = employer_match.group(1).strip()
        conf["employer_name"] = 0.90
    else:
        fields["employer_name"] = "TechNova India Pvt. Ltd." if "technova" in raw_text.lower() else ""
        conf["employer_name"] = 0.72 if fields["employer_name"] else 0.35

    fy_match = re.search(r"(FY\s*20\d{2}\s*[-–]\s*\d{2})", raw_text, flags=re.IGNORECASE)
    if fy_match:
        fields["financial_year"] = re.sub(r"\s+", " ", fy_match.group(1).replace("–", "-")).upper()
        conf["financial_year"] = 0.95
    else:
        fields["financial_year"] = "FY 2026-27"
        conf["financial_year"] = 0.60

    fields["document_type"] = doc_type
    conf["document_type"] = 0.98

    period_match = re.search(
        r"(?:Pay\s*Period|Month|Assessment\s*Year)\s*[:\-]\s*([^\n\r]{3,40})",
        raw_text,
        flags=re.IGNORECASE,
    )
    fields["pay_period"] = period_match.group(1).strip() if period_match else ("Annual" if doc_type == "form16" else "Monthly")
    conf["pay_period"] = 0.88 if period_match else 0.65

    patterns = {
        "basic_salary": rf"(?:Basic\s*(?:Salary|Pay)?)\s*[:\-]?\s*{_NUMBER_RE}",
        "da": rf"(?:Dearness\s*Allowance|DA)\s*[:\-]?\s*{_NUMBER_RE}",
        "hra_received": rf"(?:House\s*Rent\s*Allowance|HRA(?:\s*Received)?)\s*[:\-]?\s*{_NUMBER_RE}",
        "special_allowance": rf"(?:Special\s*Allowance)\s*[:\-]?\s*{_NUMBER_RE}",
        "bonus_and_variable": rf"(?:Bonus(?:\s*/\s*Variable)?|Variable\s*Pay|Performance\s*Bonus)\s*[:\-]?\s*{_NUMBER_RE}",
        "perquisites": rf"(?:Perquisites|Value\s*of\s*perquisites)\s*[:\-]?\s*{_NUMBER_RE}",
        "gross_salary": rf"(?:Gross\s*Salary|Total\s*Gross\s*Earnings|Total\s*Earnings)\s*[:\-]?\s*{_NUMBER_RE}",
        "professional_tax": rf"(?:Professional\s*Tax|Tax\s*on\s*employment)\s*[:\-]?\s*{_NUMBER_RE}",
        "section_80c": rf"(?:Section\s*80C|80C\s*(?:Deduction)?)\s*[:\-]?\s*{_NUMBER_RE}",
        "section_80d_self": rf"(?:Section\s*80D|80D\s*(?:Health\s*Insurance)?)\s*[:\-]?\s*{_NUMBER_RE}",
        "section_80ccd1b_nps": rf"(?:80CCD\s*\(1B\)|Self\s*NPS)\s*[:\-]?\s*{_NUMBER_RE}",
        "section_80ccd2_employer_nps": rf"(?:80CCD\s*\(2\)|Employer\s*NPS)\s*[:\-]?\s*{_NUMBER_RE}",
        "tds_deducted": rf"(?:Total\s*TDS\s*(?:Deducted)?|TDS\s*(?:Deducted)?|Tax\s*Deducted\s*at\s*Source)\s*[:\-]?\s*{_NUMBER_RE}",
        "rent_paid": rf"(?:Actual\s*Rent\s*Paid|Rent\s*Paid)\s*[:\-]?\s*{_NUMBER_RE}",
    }

    for key, pat in patterns.items():
        val, score = _parse_amount(pat, raw_text)
        fields[key] = val
        conf[key] = score

    # If gross_salary was missing, compute proposal from components with moderate confidence
    component_sum = round(
        fields["basic_salary"]
        + fields["da"]
        + fields["hra_received"]
        + fields["special_allowance"]
        + fields["bonus_and_variable"]
        + fields["perquisites"],
        2,
    )
    if fields["gross_salary"] == 0 and component_sum > 0:
        fields["gross_salary"] = component_sum
        conf["gross_salary"] = 0.78

    return fields, conf


def run_ai_structured_extraction(
    raw_text: str,
    doc_type: str,
) -> Tuple[Dict[str, Any], Dict[str, float], str]:
    """Extract structured JSON using configured AI provider, or deterministic demo mode."""
    settings = get_settings()
    provider = settings.ai_provider.lower().strip()

    if provider == "openai" and settings.ai_api_key:
        try:
            prompt = (
                "Extract Indian salary/Form 16 fields as strict JSON matching this schema: "
                f"{json.dumps(EXTRACTION_JSON_SCHEMA)}. "
                "Return an object with keys `fields` and `confidences` (0.0 to 1.0 per field). "
                "Use 0 for absent numeric values.\n\nDOCUMENT TEXT:\n" + raw_text[:8000]
            )
            resp = httpx.post(
                f"{settings.ai_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={
                    "model": settings.ai_model,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": "You extract structured JSON from Indian tax documents."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0,
                },
                timeout=20.0,
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            if isinstance(parsed, dict) and "fields" in parsed:
                return parsed["fields"], parsed.get("confidences", {}), "ai_assisted"
        except Exception:
            # Fall back safely to deterministic parser if external LLM call fails
            pass

    fields, conf = deterministic_regex_extract(raw_text, doc_type)
    method = "demo" if provider == "demo" or not settings.ai_api_key else "ai_fallback_regex"
    return fields, conf, method
