"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  CalendarClock,
  CheckCircle2,
  FileUp,
  IndianRupee,
  Scale,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { MonthlyTdsChart, RegimeComparisonChart } from "@/components/charts/TaxCharts";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { DeadlineItem, TaxComparisonResult, TDSProjectionResponse } from "@/lib/tax-types";

export default function DashboardPage() {
  const { taxInput, setTaxInput, isDemoMode } = useTaxSession();
  const [comparison, setComparison] = useState<TaxComparisonResult | null>(null);
  const [tdsProj, setTdsProj] = useState<TDSProjectionResponse | null>(null);
  const [deadlines, setDeadlines] = useState<DeadlineItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        if (isDemoMode) {
          const [demo, dl] = await Promise.all([
            api.demoDashboard(),
            api.getDeadlines(taxInput.financial_year),
          ]);
          if (!active) return;
          setTaxInput(demo.profile);
          setComparison(demo.comparison);
          setTdsProj(demo.tds_projection);
          setDeadlines(dl.deadlines.filter((d) => d.status === "upcoming").slice(0, 4));
        } else {
          const [comp, dl] = await Promise.all([
            api.calculateTax(taxInput),
            api.getDeadlines(taxInput.financial_year),
          ]);
          if (!active) return;
          setComparison(comp);
          const bestTax = comp[`${comp.recommended_regime}_regime`].total_tax_liability;
          const tds = await api.projectTds({
            annual_tax_liability: bestTax,
            tds_deducted_ytd: taxInput.tds_already_paid,
            months_completed: 9,
          });
          if (!active) return;
          setTdsProj(tds);
          setDeadlines(dl.deadlines.filter((d) => d.status === "upcoming").slice(0, 4));
        }
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load dashboard");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [isDemoMode]);

  const bestRegime = comparison?.recommended_regime ?? "new";
  const bestTax = comparison ? comparison[`${bestRegime}_regime`].total_tax_liability : 0;

  return (
    <AppShell
      title="Tax Overview Dashboard"
      subtitle="FY 2026-27 (AY 2027-28) deterministic summary, regime savings, TDS trajectory, and deadlines"
    >
      {isDemoMode && (
        <Alert variant="warning" className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 shrink-0" />
            <span>
              <strong>Synthetic Demo Mode:</strong> Displaying sample salaried taxpayer data (Aarav Sharma) so every chart works without uploading private files.
            </span>
          </div>
          <Link
            href="/upload"
            className="inline-flex items-center gap-1.5 rounded-lg bg-amber-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-amber-800 shrink-0"
          >
            <FileUp className="h-3.5 w-3.5" />
            Upload Your Form 16
          </Link>
        </Alert>
      )}

      {error && <Alert variant="danger">{error}</Alert>}

      {loading || !comparison || !tdsProj ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-32 w-full" />
          ))}
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-1">
                <CardDescription className="flex items-center justify-between">
                  <span>Gross Total Income</span>
                  <IndianRupee className="h-4 w-4 text-indigo-500" />
                </CardDescription>
                <CardTitle className="text-2xl tabular-nums">
                  {formatINR(comparison.new_regime.gross_total_income)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-slate-500">
                  Salary: {formatINR(comparison.new_regime.gross_salary)} • Other: {formatINR(comparison.new_regime.other_income)}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-1">
                <CardDescription className="flex items-center justify-between">
                  <span>Estimated Annual Tax</span>
                  <Scale className="h-4 w-4 text-emerald-500" />
                </CardDescription>
                <CardTitle className="text-2xl tabular-nums">
                  {formatINR(bestTax)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <Badge variant="success">
                  {bestRegime.toUpperCase()} Regime Recommended
                </Badge>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-1">
                <CardDescription className="flex items-center justify-between">
                  <span>Potential Regime Savings</span>
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                </CardDescription>
                <CardTitle className="text-2xl tabular-nums text-emerald-600 dark:text-emerald-400">
                  {formatINR(comparison.tax_savings)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-slate-500">
                  New: {formatINR(comparison.new_regime.total_tax_liability)} vs Old: {formatINR(comparison.old_regime.total_tax_liability)}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-1">
                <CardDescription className="flex items-center justify-between">
                  <span>Projected Monthly TDS</span>
                  <TrendingUp className="h-4 w-4 text-indigo-500" />
                </CardDescription>
                <CardTitle className="text-2xl tabular-nums">
                  {formatINR(tdsProj.recommended_monthly_tds)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-slate-500">
                  YTD Paid: {formatINR(tdsProj.tds_deducted_ytd)} ({tdsProj.remaining_months} mos left)
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Charts */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Old vs New Tax Regime</CardTitle>
                  <CardDescription>Taxable income, deductions & final tax liability</CardDescription>
                </div>
                <Link href="/compare" className="text-xs font-semibold text-indigo-600 hover:underline inline-flex items-center gap-1">
                  Detailed View <ArrowRight className="h-3 w-3" />
                </Link>
              </CardHeader>
              <CardContent>
                <RegimeComparisonChart comparison={comparison} />
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Monthly TDS Trajectory (Apr – Mar)</CardTitle>
                  <CardDescription>Cumulative TDS deducted vs even annual target</CardDescription>
                </div>
                <Link href="/tds" className="text-xs font-semibold text-indigo-600 hover:underline inline-flex items-center gap-1">
                  Adjust Months <ArrowRight className="h-3 w-3" />
                </Link>
              </CardHeader>
              <CardContent>
                <MonthlyTdsChart projection={tdsProj} />
              </CardContent>
            </Card>
          </div>

          {/* Quick Actions & Deadlines */}
          <div className="grid gap-6 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <CalendarClock className="h-4 w-4 text-indigo-600" />
                    Upcoming FY 2026-27 Tax Deadlines
                  </CardTitle>
                  <CardDescription>Key advance tax, proof submission, and ITR filing dates</CardDescription>
                </div>
                <Link href="/deadlines" className="text-xs font-semibold text-indigo-600 hover:underline">
                  View All
                </Link>
              </CardHeader>
              <CardContent className="space-y-3">
                {deadlines.map((d) => (
                  <div
                    key={d.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-lg border border-slate-200 p-3 dark:border-slate-800"
                  >
                    <div>
                      <p className="text-sm font-medium">{d.title}</p>
                      <p className="text-xs text-slate-500">{d.applicability}</p>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <Badge variant={d.priority === "high" ? "danger" : "info"}>
                        {d.due_date}
                      </Badge>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Quick Planning Actions</CardTitle>
                <CardDescription>Jump directly into specialized calculators</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {[
                  { href: "/upload", label: "Upload Form 16 / Payslip" },
                  { href: "/hra", label: "Calculate HRA Exemption" },
                  { href: "/simulator", label: "Run 80C / NPS What-if" },
                  { href: "/ais", label: "Reconcile AIS Mismatches" },
                  { href: "/reports", label: "Download One-Page PDF" },
                ].map((item) => (
                  <Link
                    key={item.href}
                    href={item.href}
                    className="flex items-center justify-between rounded-lg border border-slate-200 px-3.5 py-2.5 text-sm font-medium hover:border-indigo-400 hover:bg-indigo-50/40 dark:border-slate-800 dark:hover:bg-indigo-950/30"
                  >
                    <span>{item.label}</span>
                    <ArrowRight className="h-4 w-4 text-slate-400" />
                  </Link>
                ))}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </AppShell>
  );
}
