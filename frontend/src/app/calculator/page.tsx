"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Calculator, ExternalLink, Info, ArrowRight } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Select } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { TaxComparisonResult, TaxInputPayload } from "@/lib/tax-types";

const taxSchema = z.object({
  financial_year: z.string(),
  age_category: z.enum(["below_60", "senior_60_79", "super_senior_80_plus"]),
  city_type: z.enum(["metro", "non_metro"]),
  employment_type: z.enum(["salaried", "freelancer", "both"]),
  basic_salary: z.coerce.number().min(0),
  da: z.coerce.number().min(0),
  hra_received: z.coerce.number().min(0),
  special_allowance: z.coerce.number().min(0),
  bonus_and_variable: z.coerce.number().min(0),
  perquisites: z.coerce.number().min(0),
  professional_tax: z.coerce.number().min(0),
  savings_interest: z.coerce.number().min(0),
  fd_and_other_interest: z.coerce.number().min(0),
  dividend_income: z.coerce.number().min(0),
  freelance_gross_receipts: z.coerce.number().min(0),
  freelance_presumptive_44ada: z.boolean(),
  freelance_cash_receipts_pct: z.coerce.number().min(0).max(100).optional(),
  freelance_declared_profit_pct: z.coerce.number().min(0).max(100).optional(),
  freelance_actual_expenses: z.coerce.number().min(0),
  stcg_111a_gains: z.coerce.number().min(0).optional(),
  ltcg_112a_gains: z.coerce.number().min(0).optional(),
  is_govt_employee: z.boolean().optional(),
  rent_paid: z.coerce.number().min(0),
  lta_exemption: z.coerce.number().min(0),
  section_80c: z.coerce.number().min(0),
  section_80ccd1b_nps: z.coerce.number().min(0),
  section_80ccd2_employer_nps: z.coerce.number().min(0),
  section_80d_self: z.coerce.number().min(0),
  section_80d_parents: z.coerce.number().min(0),
  parents_senior_citizen: z.boolean(),
  section_24b_home_loan_interest: z.coerce.number().min(0),
  other_chapter_via_deductions: z.coerce.number().min(0),
  tds_already_paid: z.coerce.number().min(0),
  advance_tax_paid: z.coerce.number().min(0),
});

export default function TaxCalculatorPage() {
  const { taxInput, setTaxInput, setIsDemoMode } = useTaxSession();
  const [result, setResult] = useState<TaxComparisonResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const { register, handleSubmit, reset, watch } = useForm<TaxInputPayload>({
    resolver: zodResolver(taxSchema),
    defaultValues: taxInput,
  });

  const empType = watch("employment_type");

  const runCalc = async (data: TaxInputPayload) => {
    setLoading(true);
    setError(null);
    try {
      setTaxInput(data);
      const res = await api.calculateTax(data);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Calculation failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    reset(taxInput);
    runCalc(taxInput);
  }, []);

  const onSubmit = (data: TaxInputPayload) => {
    setIsDemoMode(false);
    runCalc(data);
  };

  return (
    <AppShell
      title="Deterministic Tax Calculator"
      subtitle="Calculate FY 2026-27 / FY 2025-26 Old & New Regime tax with Zod validation and statutory rules"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        <form onSubmit={handleSubmit(onSubmit)} className="lg:col-span-7 space-y-5">
          <Card>
            <CardHeader>
              <CardTitle>Taxpayer Profile & Financial Year</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Financial Year</Label>
                <Select {...register("financial_year")}>
                  <option value="FY 2026-27">FY 2026-27 (AY 2027-28)</option>
                  <option value="FY 2025-26">FY 2025-26 (AY 2026-27)</option>
                </Select>
              </div>
              <div>
                <Label>Employment Type</Label>
                <Select {...register("employment_type")}>
                  <option value="salaried">Salaried Employee</option>
                  <option value="freelancer">Freelancer / Consultant (44ADA)</option>
                  <option value="both">Salaried + Freelance Side Income</option>
                </Select>
              </div>
              <div>
                <Label>Age Category</Label>
                <Select {...register("age_category")}>
                  <option value="below_60">Individual (&lt; 60 yrs)</option>
                  <option value="senior_60_79">Senior Citizen (60 – 79 yrs)</option>
                  <option value="super_senior_80_plus">Super Senior (80+ yrs)</option>
                </Select>
              </div>
              <div>
                <Label>City Tier (HRA)</Label>
                <Select {...register("city_type")}>
                  <option value="metro">Metro (50% Basic+DA cap)</option>
                  <option value="non_metro">Non-Metro (40% Basic+DA cap)</option>
                </Select>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Salary & Other Income (Annual ₹)</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 sm:grid-cols-2">
              <div><Label>Basic Salary</Label><Input type="number" {...register("basic_salary")} /></div>
              <div><Label>Dearness Allowance (DA)</Label><Input type="number" {...register("da")} /></div>
              <div><Label>HRA Received</Label><Input type="number" {...register("hra_received")} /></div>
              <div><Label>Special Allowance</Label><Input type="number" {...register("special_allowance")} /></div>
              <div><Label>Bonus / Variable Pay</Label><Input type="number" {...register("bonus_and_variable")} /></div>
              <div><Label>Professional Tax Paid</Label><Input type="number" {...register("professional_tax")} /></div>
              <div><Label>Savings Bank Interest</Label><Input type="number" {...register("savings_interest")} /></div>
              <div><Label>FD / Other Interest</Label><Input type="number" {...register("fd_and_other_interest")} /></div>
              <div><Label>Dividend Income</Label><Input type="number" {...register("dividend_income")} /></div>
              <div><Label>STCG Equity (111A / 196 @ 20%)</Label><Input type="number" {...register("stcg_111a_gains")} /></div>
              <div><Label>LTCG Equity (112A / 198 @ 12.5% &gt; ₹1.25L)</Label><Input type="number" {...register("ltcg_112a_gains")} /></div>
              <div><Label>TDS Already Deducted</Label><Input type="number" {...register("tds_already_paid")} /></div>

              {(empType === "freelancer" || empType === "both") && (
                <>
                  <div>
                    <Label>Freelance Gross Receipts (₹)</Label>
                    <Input type="number" {...register("freelance_gross_receipts")} />
                  </div>
                  <div>
                    <Label>Cash Receipts % (≤5% unlocks ₹75L limit)</Label>
                    <Input type="number" min={0} max={100} {...register("freelance_cash_receipts_pct")} />
                  </div>
                  <div>
                    <Label>Declared Profit % (min 50% for 44ADA/58)</Label>
                    <Input type="number" min={0} max={100} {...register("freelance_declared_profit_pct")} />
                  </div>
                  <div className="flex items-center gap-2 pt-6">
                    <input type="checkbox" id="p44ada" {...register("freelance_presumptive_44ada")} />
                    <label htmlFor="p44ada" className="text-xs font-medium">
                      Use Presumptive Taxation (Sec 44ADA / Sec 58)
                    </label>
                  </div>
                </>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Exemptions & Chapter VI-A Deductions</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 sm:grid-cols-2">
              <div><Label>Annual Rent Paid (for HRA)</Label><Input type="number" {...register("rent_paid")} /></div>
              <div><Label>LTA Exemption</Label><Input type="number" {...register("lta_exemption")} /></div>
              <div><Label>Section 80C (max ₹1.5L)</Label><Input type="number" {...register("section_80c")} /></div>
              <div><Label>Self NPS 80CCD(1B) (max ₹50k)</Label><Input type="number" {...register("section_80ccd1b_nps")} /></div>
              <div><Label>Employer NPS 80CCD(2) (New & Old)</Label><Input type="number" {...register("section_80ccd2_employer_nps")} /></div>
              <div><Label>80D Health Insurance (Self)</Label><Input type="number" {...register("section_80d_self")} /></div>
              <div><Label>80D Health Insurance (Parents)</Label><Input type="number" {...register("section_80d_parents")} /></div>
              <div><Label>Home Loan Interest Sec 24(b)</Label><Input type="number" {...register("section_24b_home_loan_interest")} /></div>
            </CardContent>
          </Card>

          <Button type="submit" disabled={loading} className="w-full" size="lg">
            <Calculator className="h-4 w-4" />
            {loading ? "Computing Deterministic Tax..." : "Compute Old & New Regime Tax"}
          </Button>
        </form>

        {/* Live Result Panel */}
        <div className="lg:col-span-5 space-y-5">
          {error && <Alert variant="danger">{error}</Alert>}

          {result && (
            <>
              <Card className="border-emerald-300 dark:border-emerald-800">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle>Recommended: {result.recommended_regime.toUpperCase()} Regime</CardTitle>
                    <Badge variant="success">Save {formatINR(result.tax_savings)}</Badge>
                  </div>
                  <CardDescription>{result.governing_act}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="rounded-xl border border-indigo-200 bg-indigo-50/70 p-3.5 dark:border-indigo-800 dark:bg-indigo-950/30">
                      <p className="text-xs text-slate-500">New Regime Tax</p>
                      <p className="text-xl font-bold tabular-nums mt-1">
                        {formatINR(result.new_regime.total_tax_liability)}
                      </p>
                      <p className="text-[11px] text-slate-500 mt-1">
                        Taxable: {formatINR(result.new_regime.taxable_income)}
                      </p>
                    </div>
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 dark:border-slate-800 dark:bg-slate-800/50">
                      <p className="text-xs text-slate-500">Old Regime Tax</p>
                      <p className="text-xl font-bold tabular-nums mt-1">
                        {formatINR(result.old_regime.total_tax_liability)}
                      </p>
                      <p className="text-[11px] text-slate-500 mt-1">
                        Taxable: {formatINR(result.old_regime.taxable_income)}
                      </p>
                    </div>
                  </div>

                  {result.validation_issues.length > 0 && (
                    <Alert variant="warning" className="text-xs space-y-1">
                      {result.validation_issues.map((v, i) => (
                        <p key={i}>• {v.message}</p>
                      ))}
                    </Alert>
                  )}

                  <Link
                    href="/compare"
                    className="flex w-full items-center justify-center gap-2 rounded-lg bg-slate-900 py-2.5 text-xs font-semibold text-white hover:bg-slate-800 dark:bg-indigo-600"
                  >
                    Inspect Full Slab Breakdown
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-sm">
                    <Info className="h-4 w-4 text-indigo-500" />
                    Rule Metadata, Sources & Assumptions
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3 text-xs text-slate-600 dark:text-slate-400">
                  <p>
                    <strong>Effective:</strong> {result.effective_from} to {result.effective_to} ({result.assessment_year})
                  </p>
                  {result.section_references && (
                    <div>
                      <p className="font-semibold text-slate-700 dark:text-slate-300 mb-1">Statutory Section Mapping:</p>
                      <div className="grid grid-cols-1 gap-1 text-[11px]">
                        {Object.entries(result.section_references).slice(0, 6).map(([k, v]) => (
                          <div key={k} className="flex justify-between gap-2">
                            <span className="capitalize text-slate-500">{k.replace(/_/g, " ")}</span>
                            <span className="font-medium text-right">{v}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  <div>
                    <p className="font-semibold text-slate-700 dark:text-slate-300 mb-1">Official Sources:</p>
                    <ul className="space-y-1">
                      {result.source_urls.map((u) => (
                        <li key={u}>
                          <a
                            href={u}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-indigo-600 hover:underline dark:text-indigo-400"
                          >
                            {u} <ExternalLink className="h-3 w-3" />
                          </a>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-semibold text-slate-700 dark:text-slate-300 mb-1">Recorded Assumptions:</p>
                    <ul className="list-disc pl-4 space-y-1">
                      {result.unresolved_assumptions.map((a, idx) => (
                        <li key={idx}>{a}</li>
                      ))}
                    </ul>
                  </div>
                  <Alert variant="info" className="text-[11px]">
                    {result.disclaimer}
                  </Alert>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
