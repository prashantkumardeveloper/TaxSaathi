"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Scale } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { RegimeComparisonChart } from "@/components/charts/TaxCharts";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { TaxComparisonResult } from "@/lib/tax-types";

export default function CompareRegimesPage() {
  const { taxInput } = useTaxSession();
  const [data, setData] = useState<TaxComparisonResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .calculateTax(taxInput)
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load comparison"));
  }, [taxInput]);

  return (
    <AppShell
      title="Old vs New Regime Comparison"
      subtitle="Side-by-side deterministic breakdown for FY 2026-27 (AY 2027-28)"
    >
      {error && <Alert variant="danger">{error}</Alert>}

      {!data ? (
        <Skeleton className="h-96 w-full" />
      ) : (
        <>
          <Alert variant="success" className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="h-5 w-5" />
              <span>
                <strong>{data.recommended_regime === "new" ? "New Tax Regime" : "Old Tax Regime"}</strong> saves you{" "}
                <strong>{formatINR(data.tax_savings)}</strong> for {data.financial_year}.
              </span>
            </div>
            <Badge variant="info">{data.governing_act}</Badge>
          </Alert>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Scale className="h-5 w-5 text-indigo-600" />
                Visual Regime Comparison
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RegimeComparisonChart comparison={data} />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Detailed Line-by-Line Comparison</CardTitle>
              <CardDescription>All figures computed deterministically from your current Tax Calculator inputs</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-left text-xs uppercase text-slate-500 dark:border-slate-800">
                    <th className="py-3 pr-4">Component</th>
                    <th className="py-3 px-4">New Regime (Default)</th>
                    <th className="py-3 pl-4">Old Regime</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800 tabular-nums">
                  {[
                    ["Gross Total Income", data.new_regime.gross_total_income, data.old_regime.gross_total_income],
                    ["Total Deductions & Exemptions", data.new_regime.total_deductions, data.old_regime.total_deductions],
                    ["Net Taxable Income", data.new_regime.taxable_income, data.old_regime.taxable_income],
                    ["Slab Tax (Before Rebate)", data.new_regime.slab_tax, data.old_regime.slab_tax],
                    ["Special-Rate CG Tax (111A/112A)", data.new_regime.special_rate_tax ?? 0, data.old_regime.special_rate_tax ?? 0],
                    ["Section 87A / 156 Rebate", data.new_regime.rebate_87a, data.old_regime.rebate_87a],
                    ["87A Marginal Relief", data.new_regime.marginal_relief_87a, data.old_regime.marginal_relief_87a],
                    ["Net Surcharge", data.new_regime.net_surcharge, data.old_regime.net_surcharge],
                    ["Health & Education Cess (4%)", data.new_regime.health_education_cess, data.old_regime.health_education_cess],
                    ["Total Tax Liability", data.new_regime.total_tax_liability, data.old_regime.total_tax_liability],
                    ["TDS + Advance Tax Paid", data.new_regime.taxes_already_paid, data.old_regime.taxes_already_paid],
                    ["Net Tax Payable", data.new_regime.net_tax_payable, data.old_regime.net_tax_payable],
                    ["Estimated Refund", data.new_regime.estimated_refund, data.old_regime.estimated_refund],
                  ].map(([label, nVal, oVal], idx) => (
                    <tr key={String(label)} className={idx === 8 ? "bg-indigo-50/50 font-bold dark:bg-indigo-950/30" : ""}>
                      <td className="py-3 pr-4 font-medium">{label}</td>
                      <td className="py-3 px-4">{formatINR(Number(nVal))}</td>
                      <td className="py-3 pl-4">{formatINR(Number(oVal))}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>

          <div className="grid gap-6 lg:grid-cols-2">
            {[data.new_regime, data.old_regime].map((reg) => (
              <Card key={reg.regime}>
                <CardHeader>
                  <CardTitle>{reg.regime_label} — Slab Breakdown</CardTitle>
                  <CardDescription>Effective Tax Rate: {reg.effective_tax_rate_percent}%</CardDescription>
                </CardHeader>
                <CardContent className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 text-left text-slate-500 dark:border-slate-800">
                        <th className="py-2">Income Slab</th>
                        <th className="py-2">Rate</th>
                        <th className="py-2">Taxable</th>
                        <th className="py-2 text-right">Tax</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800 tabular-nums">
                      {reg.slab_breakdown.map((s) => (
                        <tr key={s.slab_label}>
                          <td className="py-2 font-medium">{s.slab_label}</td>
                          <td className="py-2">{s.rate_percent}%</td>
                          <td className="py-2">{formatINR(s.taxable_amount)}</td>
                          <td className="py-2 text-right font-semibold">{formatINR(s.tax_amount)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </CardContent>
              </Card>
            ))}
          </div>
        </>
      )}
    </AppShell>
  );
}
