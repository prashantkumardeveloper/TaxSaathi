import type {
  AISResponse,
  DeadlineItem,
  ExtractedDocument,
  HRAResponse,
  TaxComparisonResult,
  TaxInputPayload,
  TDSProjectionResponse,
  UserProfile,
} from "@/lib/tax-types";

const rawApiUrl = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1"
).replace(/\/+$/, "");

const API_BASE = rawApiUrl.endsWith("/api/v1")
  ? rawApiUrl
  : `${rawApiUrl}/api/v1`;

const TOKEN_KEY = "taxsaathi_token";
const USER_KEY = "taxsaathi_user";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

export function setStoredAuth(token: string, user: UserProfile) {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(TOKEN_KEY, token);
  window.localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearStoredAuth() {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(TOKEN_KEY);
  window.localStorage.removeItem(USER_KEY);
}

export function getStoredUser(): UserProfile | null {
  if (typeof window === "undefined") return null;
  const raw = window.localStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as UserProfile;
  } catch {
    return null;
  }
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    ...(init?.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  if (!(init?.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) {
        detail = typeof errBody.detail === "string" ? errBody.detail : JSON.stringify(errBody.detail);
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(detail);
  }

  return res.json() as Promise<T>;
}

export const api = {
  health: () =>
    apiFetch<{ status: string; ai_provider: string; ocr_tesseract_available: boolean; database_backend: string }>("/health"),

  demoDashboard: () =>
    apiFetch<{
      is_synthetic_demo: boolean;
      demo_label: string;
      profile: TaxInputPayload;
      comparison: TaxComparisonResult;
      tds_projection: TDSProjectionResponse;
    }>("/demo/dashboard"),

  demoLogin: () =>
    apiFetch<{ access_token: string; user: UserProfile }>("/auth/demo-login", {
      method: "POST",
    }),

  login: (email: string, password: string) =>
    apiFetch<{ access_token: string; user: UserProfile }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  register: (payload: {
    email: string;
    full_name: string;
    password: string;
    city_tier: string;
    age_category: string;
  }) =>
    apiFetch<{ access_token: string; user: UserProfile }>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getRules: (financialYear = "FY 2026-27") =>
    apiFetch<{ supported_years: string[]; rules: Record<string, unknown> }>(
      `/tax/rules?financial_year=${encodeURIComponent(financialYear)}`
    ),

  calculateTax: (payload: TaxInputPayload) =>
    apiFetch<TaxComparisonResult>("/tax/calculate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  calculateHra: (payload: {
    basic_salary: number;
    da: number;
    hra_received: number;
    actual_rent_paid: number;
    city_type: "metro" | "non_metro";
  }) =>
    apiFetch<HRAResponse>("/tax/hra", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  simulateWhatIf: (payload: {
    base_input: TaxInputPayload;
    extra_80c: number;
    extra_80d: number;
    extra_nps_80ccd1b: number;
    extra_employer_nps_80ccd2: number;
    extra_home_loan_24b: number;
    extra_rent_paid: number;
  }) =>
    apiFetch<{
      baseline: TaxComparisonResult;
      simulated: TaxComparisonResult;
      baseline_best_tax: number;
      simulated_best_tax: number;
      additional_tax_saved: number;
      new_regime_delta: number;
      old_regime_delta: number;
      suggestions: { id: string; title: string; description: string; estimated_savings: number }[];
    }>("/tax/simulate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  projectTds: (payload: {
    annual_tax_liability: number;
    tds_deducted_ytd: number;
    months_completed: number;
  }) =>
    apiFetch<TDSProjectionResponse>("/tax/tds-projection", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listDocuments: () => apiFetch<{ documents: ExtractedDocument[] }>("/documents"),

  uploadDocument: (file: File, documentType: "form16" | "payslip") => {
    const form = new FormData();
    form.append("file", file);
    form.append("document_type", documentType);
    return apiFetch<{ document: ExtractedDocument }>("/documents/upload", {
      method: "POST",
      body: form,
    });
  },

  reviewDocument: (docId: string, extracted_fields: Record<string, string | number>) =>
    apiFetch<{ document: ExtractedDocument }>(`/documents/${docId}/review`, {
      method: "PUT",
      body: JSON.stringify({ extracted_fields, status: "reviewed" }),
    }),

  deleteDocument: (docId: string) =>
    apiFetch<{ deleted: boolean; id: string }>(`/documents/${docId}`, {
      method: "DELETE",
    }),

  getAis: () => apiFetch<AISResponse>("/ais"),

  addAisRecord: (payload: {
    financial_year: string;
    source_category: string;
    payer_name: string;
    reported_amount: number;
    user_declared_amount: number;
    tds_reported: number;
    tds_claimed: number;
  }) =>
    apiFetch<AISResponse>("/ais/records", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  importAisFile: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return apiFetch<AISResponse>("/ais/import", {
      method: "POST",
      body: form,
    });
  },

  deleteAisRecord: (recordId: string) =>
    apiFetch<{ deleted: boolean; id: string }>(`/ais/records/${recordId}`, {
      method: "DELETE",
    }),

  getDeadlines: (financialYear = "FY 2026-27") =>
    apiFetch<{ financial_year: string; deadlines: DeadlineItem[] }>(
      `/deadlines?financial_year=${encodeURIComponent(financialYear)}`
    ),

  getProfile: () =>
    apiFetch<{
      user: UserProfile;
      storage_stats: { documents_count: number; ais_records_count: number };
    }>("/profile"),

  updateProfile: (payload: Partial<UserProfile>) =>
    apiFetch<{ updated: boolean; user: UserProfile }>("/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  deleteAllData: () =>
    apiFetch<{
      deleted_documents: number;
      deleted_files_from_disk: number;
      deleted_ais_records: number;
      deleted_calculation_history: number;
    }>("/profile/data", { method: "DELETE" }),

  downloadOnePagePdf: async (
    taxpayerName: string,
    taxInput: TaxInputPayload,
    isDemo = true
  ): Promise<Blob> => {
    const token = getStoredToken();
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(`${API_BASE}/reports/one-page-pdf`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        taxpayer_name: taxpayerName,
        tax_input: taxInput,
        is_demo: isDemo,
      }),
    });
    if (!res.ok) throw new Error("Failed to generate PDF report");
    return res.blob();
  },
};
