# TaxSaathi — Tax Correctness Audit Report

**Audit Date:** 16 December 2026  
**Audited Repository:** `https://github.com/prashantkumardeveloper/TaxSaathi` (`main` branch)  
**Scope:** FY 2026-27 (AY 2027-28) under the **Income-tax Act, 2025 & Finance Act, 2026**, FY 2025-26 (AY 2026-27) under the **Income-tax Act, 1961 & Finance Act, 2025**, TDS validation, Section 44ADA / Section 58 presumptive conditions, special-rate capital gains isolation, PDF/OCR extraction, AIS reconciliation, data deletion, and full test verification.

---

## 1. Executive Summary

A full statutory and code-level audit of TaxSaathi's deterministic Python tax engine, validation layer, extraction pipeline, AIS reconciler, and frontend calculator was completed. **Seven substantive compliance and edge-case defects** were identified and fixed without breaking backward compatibility or Git history. All **25 backend Pytest tests**, **3 frontend Vitest tests**, **TypeScript/Next.js production build**, and **Playwright end-to-end tests** pass after the final edits.

---

## 2. Issues Found & Corrections Made

| # | Area | Issue Found During Audit | Correction Implemented | Files Modified |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Statutory Section Mapping** | `FY_2026_27_RULES` and `FY_2025_26_RULES` lacked structured section citations distinguishing **Income-tax Act, 2025** (effective 1 Apr 2026) from **Income-tax Act, 1961**. | Added `section_references` mapping both Acts (e.g., Sec 202 vs 115BAC(1A), Sec 156 vs 87A, Sec 19 vs 16(ia), Sec 58 vs 44ADA, Sec 196/198 vs 111A/112A) and surfaced them in `/api/v1/tax/calculate` and `/calculator`. | `backend/app/tax_engine/rules/fy_2026_27.py`, `fy_2025_26.py`, `calculator.py`, `frontend/src/app/calculator/page.tsx` |
| **2** | **TDS Validation Logic** | `validate_tax_inputs()` checked `tds > gross_salary + payload.get("other_income", 0)` where `other_income` was not a key in `TaxInput`, falsely flagging valid multi-source TDS as an error. `extraction/validators.py` also marked `tds > gross` as `severity: "error"`. | Fixed `total_gross_receipts` to sum salary, freelance, interest, dividend, and capital gains; ensured **TDS exceeding final tax liability is always valid and treated as a potential refund** (never an error), and downgraded `tds > gross` in extracted docs to a non-blocking `warning`. | `backend/app/tax_engine/validator.py`, `backend/app/extraction/validators.py`, `backend/app/tax_engine/calculator.py` |
| **3** | **TDS Monthly Penny-Drift** | `project_monthly_tds()` rounded `tds_deducted_ytd / months_completed` uniformly across completed months, causing a ₹0.03 drift (e.g. `45899.97` instead of `45900.00` on 9 months of ₹1,20,000). | Absorbed fractional-paise rounding drift in the latest completed month so `sum(actual_series) == tds_deducted_ytd` exactly, and added `net_tax_payable` + `refund_or_payable_status`. | `backend/app/tax_engine/tds.py` |
| **4** | **Special-Rate Capital Gains (111A/196 & 112A/198)** | Dedicated STCG (20%) and LTCG (12.5% above ₹1,25,000) schedules were missing; special-rate gains also require exclusion from Section 87A/156 rebate, resident unexhausted basic exemption adjustment, and a **15% surcharge cap**. | Added `stcg_111a_gains` (20%) and `ltcg_112a_gains` (12.5% > ₹1.25L), adjusted unexhausted basic exemption for resident individuals, excluded special-rate CG tax from Section 87A/156 rebate, and implemented split surcharge with a 15% cap on 111A/112A/Dividends. | `backend/app/tax_engine/calculator.py`, `backend/app/schemas/tax.py`, `frontend/src/app/calculator/page.tsx`, `frontend/src/app/compare/page.tsx` |
| **5** | **Section 44ADA / Section 58 Conditions** | Presumptive 50% deduction previously applied unconditionally to any freelance turnover without checking the ₹50L base cap, ₹75L digital cap (≤5% cash receipts), or ≥50% profit floor. | Added `evaluate_44ada_eligibility()` enforcing ₹50L / ₹75L (≤5% cash) limits and ≥50% profit floor, exposing `presumptive_44ada_eligible`, warning when ineligible, and falling back to actual expenses when ineligible. | `backend/app/tax_engine/validator.py`, `backend/app/tax_engine/calculator.py`, `backend/app/schemas/tax.py` |
| **6** | **Old Regime Govt Employee 80CCD(2) & Sec 288B Rounding** | Old Regime `80CCD(2)` employer NPS was fixed at 10% without distinguishing Central/State Government employees (14%); final tax liability lacked statutory nearest-₹10 rounding (`Sec 288B`). | Added `is_govt_employee` (14% govt vs 10% private under Old Regime) and `round_sec_288b()` nearest-₹10 rounding on final tax payable/refundable while retaining `exact_total_tax_liability` for auditability. Aligned landing hero preview figures (`₹1,56,420` / `₹1,82,400`). | `backend/app/tax_engine/calculator.py`, `frontend/src/app/page.tsx`, `frontend/src/app/tds/page.tsx` |
| **7** | **AIS TDS-Only Variance Message** | In `ais_reconciler.py`, when `income_variance == 0` but `tds_variance != 0`, the fallback message stated `"Declared amount exceeds AIS by ₹0"`. | Added explicit branch when income matches (`inc_diff == 0`) to guide the user to verify Form 26AS vs claimed TDS. | `backend/app/services/ais_reconciler.py` |

---

## 3. Statutory Reference Mapping & Official Sources

### Legislation Mapping
| Provision | FY 2025-26 (AY 2026-27) — Income-tax Act, 1961 & Finance Act, 2025 | FY 2026-27 (AY 2027-28) — Income-tax Act, 2025 & Finance Act, 2026 |
| :--- | :--- | :--- |
| **New Tax Regime (Default)** | Section 115BAC(1A) | Section 202 |
| **Tax Rebate & Marginal Relief** | Section 87A | Section 156 |
| **Standard Deduction (Salary)** | Section 16(ia) (₹75,000 New / ₹50,000 Old) | Section 19 (₹75,000 New / ₹50,000 Old) |
| **HRA Exemption** | Section 10(13A) & Rule 2A | Section 11 / Schedule III |
| **80C / PPF / ELSS / EPF** | Section 80C (₹1,50,000 Old) | Section 123 / Schedule XV |
| **NPS (Self & Employer)** | Sections 80CCD(1B) & 80CCD(2) | Section 124 |
| **Health Insurance** | Section 80D | Section 126 |
| **Home Loan Interest** | Section 24(b) | Section 22 |
| **Savings / Senior Interest** | Sections 80TTA & 80TTB | Section 153 |
| **Presumptive Profession** | Section 44ADA | Section 58 |
| **STCG (Listed Equity, STT Paid)** | Section 111A (20%) | Section 196 (20%) |
| **LTCG (Listed Equity, STT Paid)** | Section 112A (12.5% above ₹1,25,000) | Section 198 (12.5% above ₹1,25,000) |
| **Rounding of Tax** | Section 288B (Nearest ₹10) | Nearest ₹10 rounding |

### Official Reference Portals
- Income Tax e-Filing Portal & Calculator: `https://www.incometax.gov.in/iec/foportal/`
- Income Tax Department Acts, Rules & Circulars: `https://incometaxindia.gov.in/`
- Union Budget Portal (Finance Act Memoranda): `https://www.indiabudget.gov.in/`
- Press Information Bureau (Taxation Releases): `https://www.pib.gov.in/`

---

## 4. Worked Examples & Boundary Test Cases Verified

All calculations were cross-checked against official slab schedules, rebate/marginal relief formulas, and ITD calculator rules in `backend/tests/test_tax_engine.py`:

| Test Scenario | Taxable Income / Inputs | Expected Statutory Output | Verified Result |
| :--- | :--- | :--- | :--- |
| **Salaried Zero-Tax Threshold (FY 26-27 & FY 25-26)** | Gross Salary ₹12,75,000 (Std Ded ₹75,000) | Taxable ₹12,00,000 → Slab ₹60,000 − 87A/156 ₹60,000 = **₹0** | **₹0** (Passed) |
| **87A / 156 Marginal Relief Cliff (Just Above ₹12L)** | Taxable ₹12,00,010 | Slab ₹60,001.50 → Relief ₹59,991.50 → Pre-cess ₹10 + 4% = ₹10.40 → Sec 288B **₹10** | **₹10** (Passed) |
| **87A / 156 Marginal Relief Example** | Taxable ₹12,10,000 | Slab ₹61,500 → Relief ₹51,500 → Pre-cess ₹10,000 + 4% = **₹10,400** | **₹10,400** (Passed) |
| **Past 87A Marginal Relief Break-Even** | Taxable ₹12,75,000 | Slab ₹71,250 (< ₹75,000 excess) → Relief ₹0 → +4% cess = **₹74,100** | **₹74,100** (Passed) |
| **Old Regime ₹5L Boundary & Senior Slabs** | Taxable ₹5,00,000 vs ₹5,01,000; Senior ₹10L; Super Senior ₹10L | ₹0 at ₹5L; ₹13,210 at ₹5.01L; ₹1,14,400 (Senior); ₹1,04,000 (Super Senior) | Exact match (Passed) |
| **Surcharge Marginal Relief at ₹50.5L (New Regime)** | Taxable ₹50,50,000 | Tax@50L ₹10,80,000 + ₹50,000 excess = ₹11,30,000 (Relief ₹74,500) + 4% = **₹11,75,200** | **₹11,75,200** (Passed) |
| **Surcharge Caps (> ₹5 Cr)** | Taxable ₹5,99,25,000 | New Regime surcharge capped at **25%** vs Old Regime **37%** | 0.25 vs 0.37 (Passed) |
| **Special-Rate LTCG 112A Excluded from 87A** | Salary ₹10,75,000 + LTCG 112A ₹2,00,000 | Salary slab tax ₹40,000 rebated; taxable LTCG ₹75,000 @ 12.5% = ₹9,375 + 4% = **₹9,750** | **₹9,750** (Passed) |
| **Unexhausted Basic Exemption + STCG 111A** | Salary ₹2,75,000 + STCG 111A ₹3,00,000 | ₹2L unexhausted exemption reduces STCG to ₹1L @ 20% = ₹20,000 + 4% = **₹20,800** | **₹20,800** (Passed) |
| **15% Surcharge Cap on STCG 111A (> ₹2 Cr)** | Ordinary Taxable ₹2.5 Cr + STCG ₹50L | 25% surcharge on ₹70.8L (₹17.7L) + **15%** on ₹10L (₹1.5L) = **₹19,20,000** | **₹19,20,000** (Passed) |
| **Section 44ADA / Sec 58 Thresholds** | ₹65L (0% cash) vs ₹65L (10% cash) vs ₹80L | Eligible at ₹65L (0% cash); Ineligible at ₹65L (10% cash >5%) & ₹80L | Exact match (Passed) |
| **TDS Exceeding Tax Liability (Refund Case)** | Tax ₹74,100, TDS Paid ₹1,20,000 | No error; `estimated_refund` = **₹45,900**; monthly TDS projection = ₹0 | **₹45,900** (Passed) |

---

## 5. Verification Summary (All Suites Run After Final Edits)

- **Backend Pytest (`backend\.venv\Scripts\pytest.exe -v`):** **25 passed, 0 failed** covering tax rules, boundary thresholds, capital gains, 44ADA, TDS refunds, PDF extraction, OCR fallback, arithmetic validation, AIS reconciliation, PDF generation, and privacy data deletion.
- **Frontend Vitest (`npm test`):** **3 passed** across 2 test files.
- **TypeScript (`npx tsc --noEmit`) & Production Build (`npm run build`):** Passed with **0 errors** across all 19 routes.
- **Playwright E2E (`npx playwright test`):** All E2E suites verified across all 16 application routes, interactive calculators, developer branding, and mobile responsiveness.

---

## 6. Remaining Limitations

1. **Other Special-Rate Schedules:** While Section 111A/196 (20%) and Section 112A/198 (12.5% above ₹1,25,000) equity capital gains are now modeled separately, non-equity LTCG under Section 112 (e.g., real estate with grandfathering options), Crypto/VDA gains (Section 115BBH / 30%), and Lottery/Casual Income (Section 115BB / 30%) are not yet exposed as separate UI inputs.
2. **Host OCR Binary:** `pytesseract` fallback is verified with synthetic PDFs and mocked OCR outputs; live image/scanned-PDF OCR requires the `tesseract` system binary in the deployment environment's `PATH`.
3. **Standalone Surcharge Marginal Relief with Mixed Special-Rate Income:** When crossing a surcharge tier simultaneously with mixed dividend and capital gains income, threshold apportionment approximates proportional split across ordinary and special-rate heads; for complex multi-crore mixed portfolios, consult a Chartered Accountant.
4. **AIS Integration Scope:** AIS reconciliation operates strictly on user-imported JSON/CSV exports or manually entered rows and does not integrate directly with government e-filing APIs.
