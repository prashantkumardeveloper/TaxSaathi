"""AIS (Annual Information Statement) Import & Mismatch Reconciliation Service.

Note: TaxSaathi works with user-imported AIS JSON/CSV files or structured entries.
It does not claim direct government portal API integration.
"""

import csv
import io
import json
from typing import Any, Dict, List

from app.models.entities import AISRecord


def reconcile_ais_records(records: List[AISRecord]) -> Dict[str, Any]:
    """Compare AIS-reported amounts and TDS against user-declared figures."""
    items: List[Dict[str, Any]] = []
    total_reported = 0.0
    total_declared = 0.0
    total_tds_reported = 0.0
    total_tds_claimed = 0.0
    mismatch_count = 0

    for r in records:
        inc_diff = round(r.reported_amount - r.user_declared_amount, 2)
        tds_diff = round(r.tds_reported - r.tds_claimed, 2)

        if abs(inc_diff) <= 100 and abs(tds_diff) <= 50:
            status = "matched"
            recommendation = "No action needed; AIS matches declared figures."
        elif abs(inc_diff) <= 2500 and abs(tds_diff) <= 250:
            status = "minor_variance"
            mismatch_count += 1
            recommendation = "Small variance detected. Verify bank passbook / Form 26AS / interest certificate before filing."
        else:
            status = "mismatch"
            mismatch_count += 1
            if inc_diff > 0:
                recommendation = (
                    f"AIS reports ₹{inc_diff:,.0f} higher income than declared. "
                    "Include omitted income in ITR or submit feedback on Income Tax AIS portal if incorrect."
                )
            elif inc_diff < 0:
                recommendation = (
                    f"Declared amount exceeds AIS by ₹{abs(inc_diff):,.0f}. "
                    "Retain Form 16 / bank statements in case of verification."
                )
            else:
                recommendation = (
                    f"Income matches, but TDS credit differs by ₹{abs(tds_diff):,.0f} "
                    "(verify Form 26AS vs TDS claimed in ITR)."
                )

        total_reported += r.reported_amount
        total_declared += r.user_declared_amount
        total_tds_reported += r.tds_reported
        total_tds_claimed += r.tds_claimed

        items.append(
            {
                "id": r.id,
                "financial_year": r.financial_year,
                "source_category": r.source_category,
                "payer_name": r.payer_name,
                "reported_amount": round(r.reported_amount, 2),
                "user_declared_amount": round(r.user_declared_amount, 2),
                "income_variance": inc_diff,
                "tds_reported": round(r.tds_reported, 2),
                "tds_claimed": round(r.tds_claimed, 2),
                "tds_variance": tds_diff,
                "status": status,
                "recommendation": recommendation,
                "is_synthetic_demo": r.is_synthetic_demo,
            }
        )

    return {
        "disclaimer": (
            "AIS Reconciliation uses uploaded JSON/CSV or manually entered AIS rows. "
            "TaxSaathi does not connect directly to the Income Tax Department portal."
        ),
        "summary": {
            "total_entries": len(items),
            "mismatch_count": mismatch_count,
            "matched_count": len(items) - mismatch_count,
            "total_ais_reported_income": round(total_reported, 2),
            "total_user_declared_income": round(total_declared, 2),
            "net_income_gap": round(total_reported - total_declared, 2),
            "total_tds_reported": round(total_tds_reported, 2),
            "total_tds_claimed": round(total_tds_claimed, 2),
            "net_tds_gap": round(total_tds_reported - total_tds_claimed, 2),
        },
        "items": items,
    }


def parse_imported_ais_file(filename: str, raw_bytes: bytes) -> List[Dict[str, Any]]:
    """Parse JSON or CSV AIS export uploaded by the user."""
    text = raw_bytes.decode("utf-8-sig", errors="replace").strip()
    lower = filename.lower()

    if lower.endswith(".json"):
        data = json.loads(text)
        rows = data if isinstance(data, list) else data.get("records", data.get("ais_records", []))
        normalized = []
        for row in rows:
            normalized.append(
                {
                    "financial_year": str(row.get("financial_year", "FY 2026-27")),
                    "source_category": str(row.get("source_category") or row.get("category") or "Other Income"),
                    "payer_name": str(row.get("payer_name") or row.get("source") or "Unknown Payer"),
                    "reported_amount": float(row.get("reported_amount", 0) or 0),
                    "user_declared_amount": float(row.get("user_declared_amount", 0) or 0),
                    "tds_reported": float(row.get("tds_reported", 0) or 0),
                    "tds_claimed": float(row.get("tds_claimed", 0) or 0),
                }
            )
        return normalized

    if lower.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        normalized = []
        for row in reader:
            normalized.append(
                {
                    "financial_year": str(row.get("financial_year") or "FY 2026-27"),
                    "source_category": str(row.get("source_category") or row.get("category") or "Other Income"),
                    "payer_name": str(row.get("payer_name") or row.get("payer") or "Unknown Payer"),
                    "reported_amount": float(row.get("reported_amount") or 0),
                    "user_declared_amount": float(row.get("user_declared_amount") or 0),
                    "tds_reported": float(row.get("tds_reported") or 0),
                    "tds_claimed": float(row.get("tds_claimed") or 0),
                }
            )
        return normalized

    raise ValueError("Unsupported AIS file format. Please upload a .json or .csv file.")
