export interface TaxInputPayload {
  financial_year: string;
  age_category: "below_60" | "senior_60_79" | "super_senior_80_plus";
  city_type: "metro" | "non_metro";
  employment_type: "salaried" | "freelancer" | "both";
  is_govt_employee?: boolean;
  basic_salary: number;
  da: number;
  hra_received: number;
  special_allowance: number;
  bonus_and_variable: number;
  perquisites: number;
  professional_tax: number;
  savings_interest: number;
  fd_and_other_interest: number;
  dividend_income: number;
  freelance_gross_receipts: number;
  freelance_presumptive_44ada: boolean;
  freelance_cash_receipts_pct?: number;
  freelance_declared_profit_pct?: number;
  freelance_actual_expenses: number;
  stcg_111a_gains?: number;
  ltcg_112a_gains?: number;
  rent_paid: number;
  lta_exemption: number;
  section_80c: number;
  section_80ccd1b_nps: number;
  section_80ccd2_employer_nps: number;
  section_80d_self: number;
  section_80d_parents: number;
  parents_senior_citizen: boolean;
  section_24b_home_loan_interest: number;
  other_chapter_via_deductions: number;
  tds_already_paid: number;
  advance_tax_paid: number;
}

export interface SlabItem {
  slab_label: string;
  rate_percent: number;
  taxable_amount: number;
  tax_amount: number;
}

export interface RegimeResult {
  regime: "new" | "old";
  regime_label: string;
  gross_salary: number;
  freelance_net_income: number;
  other_income: number;
  gross_total_income: number;
  deductions: Record<string, number>;
  total_deductions: number;
  taxable_income: number;
  slab_breakdown: SlabItem[];
  slab_tax: number;
  special_rate_tax?: number;
  stcg_111a_tax?: number;
  ltcg_112a_tax?: number;
  rebate_87a: number;
  marginal_relief_87a: number;
  tax_after_rebate: number;
  gross_surcharge: number;
  surcharge_marginal_relief: number;
  net_surcharge: number;
  health_education_cess: number;
  total_tax_liability: number;
  taxes_already_paid: number;
  net_tax_payable: number;
  estimated_refund: number;
  effective_tax_rate_percent: number;
}

export interface TaxComparisonResult {
  financial_year: string;
  assessment_year: string;
  effective_from: string;
  effective_to: string;
  governing_act: string;
  section_references?: Record<string, string>;
  source_urls: string[];
  unresolved_assumptions: string[];
  disclaimer: string;
  validation_issues: { severity: string; field: string; message: string }[];
  new_regime: RegimeResult;
  old_regime: RegimeResult;
  recommended_regime: "new" | "old";
  tax_savings: number;
}

export interface ExtractedDocument {
  id: string;
  filename: string;
  document_type: "form16" | "payslip" | "ais";
  file_hash: string;
  file_size_bytes: number;
  extraction_method: string;
  status: string;
  overall_confidence: number;
  raw_text_preview: string;
  extracted_fields: Record<string, string | number>;
  field_confidences: Record<string, number>;
  missing_fields: string[];
  validation_issues: { severity: string; field: string; message: string }[];
  is_duplicate: boolean;
  is_synthetic_demo: boolean;
  created_at: string | null;
  expires_at: string | null;
}

export interface AISItem {
  id: string;
  financial_year: string;
  source_category: string;
  payer_name: string;
  reported_amount: number;
  user_declared_amount: number;
  income_variance: number;
  tds_reported: number;
  tds_claimed: number;
  tds_variance: number;
  status: "matched" | "minor_variance" | "mismatch";
  recommendation: string;
  is_synthetic_demo: boolean;
}

export interface AISResponse {
  disclaimer: string;
  summary: {
    total_entries: number;
    mismatch_count: number;
    matched_count: number;
    total_ais_reported_income: number;
    total_user_declared_income: number;
    net_income_gap: number;
    total_tds_reported: number;
    total_tds_claimed: number;
    net_tds_gap: number;
  };
  items: AISItem[];
}

export interface TDSProjectionResponse {
  annual_tax_liability: number;
  tds_deducted_ytd: number;
  months_completed: number;
  remaining_months: number;
  remaining_tax_to_deduct: number;
  recommended_monthly_tds: number;
  estimated_year_end_balance: number;
  estimated_refund: number;
  schedule: {
    month: string;
    month_index: number;
    status: "actual" | "projected";
    monthly_tds: number;
    cumulative_tds: number;
    target_cumulative: number;
  }[];
}

export interface HRAResponse {
  basic_plus_da: number;
  hra_received: number;
  actual_rent_paid: number;
  city_type: "metro" | "non_metro";
  metro_percent: number;
  rule_actual_hra: number;
  rule_percent_of_salary: number;
  rule_rent_minus_10_pct: number;
  exempt_hra: number;
  taxable_hra: number;
  limiting_factor: string;
}

export interface DeadlineItem {
  id: string;
  title: string;
  due_date: string;
  category: string;
  applicability: string;
  status: "completed" | "upcoming";
  priority: "high" | "medium";
}

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  pan_masked: string;
  employer_name: string;
  age_category: "below_60" | "senior_60_79" | "super_senior_80_plus";
  employment_type: "salaried" | "freelancer" | "both";
  city_tier: "metro" | "non_metro";
  financial_year: string;
  preferred_regime: "new" | "old";
  is_demo: boolean;
  auto_delete_hours: number;
}

export const DEFAULT_DEMO_INPUT: TaxInputPayload = {
  financial_year: "FY 2026-27",
  age_category: "below_60",
  city_type: "metro",
  employment_type: "salaried",
  basic_salary: 900_000,
  da: 0,
  hra_received: 450_000,
  special_allowance: 320_000,
  bonus_and_variable: 180_000,
  perquisites: 0,
  professional_tax: 2_400,
  savings_interest: 14_500,
  fd_and_other_interest: 28_000,
  dividend_income: 6_500,
  freelance_gross_receipts: 0,
  freelance_presumptive_44ada: true,
  freelance_cash_receipts_pct: 0,
  freelance_declared_profit_pct: 50,
  freelance_actual_expenses: 0,
  stcg_111a_gains: 0,
  ltcg_112a_gains: 0,
  is_govt_employee: false,
  rent_paid: 360_000,
  lta_exemption: 25_000,
  section_80c: 150_000,
  section_80ccd1b_nps: 50_000,
  section_80ccd2_employer_nps: 72_000,
  section_80d_self: 25_000,
  section_80d_parents: 35_000,
  parents_senior_citizen: true,
  section_24b_home_loan_interest: 0,
  other_chapter_via_deductions: 0,
  tds_already_paid: 148_500,
  advance_tax_paid: 0,
};
