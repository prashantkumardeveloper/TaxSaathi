"use client";

import React, { useEffect, useState } from "react";
import { TrendingUp } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { MonthlyTdsChart } from "@/components/charts/TaxCharts";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { TDSProjectionResponse } from "@/lib/tax-types";

export default function TdsProjectionPage() {
  const { taxInput } = useTaxSession();
  const [annualTax, setAnnualTax] = useState(156_416);
  const [tdsYtd, setTdsYtd] = useState(taxInput.tds_already_paid);
  const [monthsCompleted, setMonthsCompleted] = useState(9);
  const [proj, setProj] = useState<TDSProjectionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadFromProfile = async () => {
    try {
      const comp = await api.calculateTax(taxInput);
      const bestTax = comp[`${comp.recommended_regime}_regime`].total_tax_liability;
      setAnnualTax(bestTax);
      setTdsYtd(taxInput.tds_already_paid);
      const res = await api.projectTds({
        annual_tax_liability: bestTax,
        tds_deducted_ytd: taxInput.tds_already_paid,
        months_completed: monthsCompleted,
      });
      setProj(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load TDS projection");
    }
  };

  const recalculate = async () => {
    setError(null);
    try {
      const res = await api.projectTds({
        annual_tax_liability: annualTax,
        tds_deducted_ytd: tdsYtd,
        months_completed: monthsCompleted,
      });
      setProj(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Projection failed");
    }
  };

  useEffect(() => {
    loadFromProfile();
  }, []);

  return (
    <AppShell
      title="Monthly TDS Projection"
      subtitle="Project April – March payroll TDS deductions and detect excess TDS refunds early"
    >
      {error && <Alert variant="danger">{error}</Alert>}

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-4 h-fit">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-indigo-600" />
              TDS Parameters
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Estimated Annual Tax Liability (₹)</Label>
              <Input type="number" min={0} value={annualTax} onChange={(e) => setAnnualTax(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>TDS Deducted Year-to-Date (₹)</Label>
              <Input type="number" min={0} value={tdsYtd} onChange={(e) => setTdsYtd(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>FY Months Completed (Apr = 1 ... Mar = 12)</Label>
              <Input
                type="number"
                min={0}
                max={12}
                value={monthsCompleted}
                onChange={(e) => setMonthsCompleted(Math.max(0, Math.min(12, Number(e.target.value) || 0)))}
              />
            </div>
            <Button onClick={recalculate} className="w-full">
              Update TDS Projection
            </Button>
          </CardContent>
        </Card>

        <div className="lg:col-span-8 space-y-5">
          {proj && (
            <>
              <div className="grid gap-4 sm:grid-cols-3">
                <Card>
                  <CardHeader className="pb-1">
                    <CardDescription>Remaining Tax to Deduct</CardDescription>
                    <CardTitle className="text-xl tabular-nums">
                      {formatINR(proj.remaining_tax_to_deduct)}
                    </CardTitle>
                  </CardHeader>
                </Card>
                <Card>
                  <CardHeader className="pb-1">
                    <CardDescription>Recommended Monthly TDS</CardDescription>
                    <CardTitle className="text-xl tabular-nums text-indigo-600">
                      {formatINR(proj.recommended_monthly_tds)}
                    </CardTitle>
                  </CardHeader>
                </Card>
                <Card>
                  <CardHeader className="pb-1">
                    <CardDescription>Estimated Refund</CardDescription>
                    <CardTitle className="text-xl tabular-nums text-emerald-600">
                      {formatINR(proj.estimated_refund)}
                    </CardTitle>
                  </CardHeader>
                </Card>
              </div>

              <Card>
                <CardHeader>
                  <CardTitle>Cumulative TDS vs Target Curve</CardTitle>
                </CardHeader>
                <CardContent>
                  <MonthlyTdsChart projection={proj} />
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>12-Month Schedule (FY Apr – Mar)</CardTitle>
                </CardHeader>
                <CardContent className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 text-left text-slate-500 dark:border-slate-800">
                        <th className="py-2">Month</th>
                        <th className="py-2">Status</th>
                        <th className="py-2">Monthly TDS</th>
                        <th className="py-2 text-right">Cumulative TDS</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800 tabular-nums">
                      {proj.schedule.map((row) => (
                        <tr key={row.month}>
                          <td className="py-2 font-medium">{row.month}</td>
                          <td className="py-2">
                            <Badge variant={row.status === "actual" ? "success" : "info"}>
                              {row.status}
                            </Badge>
                          </td>
                          <td className="py-2">{formatINR(row.monthly_tds)}</td>
                          <td className="py-2 text-right font-semibold">{formatINR(row.cumulative_tds)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
