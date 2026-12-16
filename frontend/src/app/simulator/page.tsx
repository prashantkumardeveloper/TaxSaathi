"use client";

import React, { useEffect, useState } from "react";
import { SlidersHorizontal, Sparkles } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { WhatIfBarChart } from "@/components/charts/TaxCharts";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";

export default function WhatIfSimulatorPage() {
  const { taxInput } = useTaxSession();
  const [extra80c, setExtra80c] = useState(0);
  const [extra80d, setExtra80d] = useState(0);
  const [extraNps1b, setExtraNps1b] = useState(0);
  const [extraEmpNps2, setExtraEmpNps2] = useState(54_000);
  const [extraHomeLoan, setExtraHomeLoan] = useState(0);
  const [extraRent, setExtraRent] = useState(0);
  const [simResult, setSimResult] = useState<Awaited<ReturnType<typeof api.simulateWhatIf>> | null>(null);
  const [error, setError] = useState<string | null>(null);

  const runSim = async () => {
    setError(null);
    try {
      const res = await api.simulateWhatIf({
        base_input: taxInput,
        extra_80c: extra80c,
        extra_80d: extra80d,
        extra_nps_80ccd1b: extraNps1b,
        extra_employer_nps_80ccd2: extraEmpNps2,
        extra_home_loan_24b: extraHomeLoan,
        extra_rent_paid: extraRent,
      });
      setSimResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Simulation failed");
    }
  };

  useEffect(() => {
    runSim();
  }, [extra80c, extra80d, extraNps1b, extraEmpNps2, extraHomeLoan, extraRent]);

  return (
    <AppShell
      title="Tax What-if Simulator"
      subtitle="Test incremental 80C, 80D, NPS 80CCD(1B)/(2), Home Loan 24(b), and HRA rent changes in real time"
    >
      {error && <Alert variant="danger">{error}</Alert>}

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <SlidersHorizontal className="h-5 w-5 text-indigo-600" />
              Incremental Investment Levers
            </CardTitle>
            <CardDescription>Adjust additional investments over your baseline profile</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              { label: "Extra Employer NPS 80CCD(2) (Both Regimes)", val: extraEmpNps2, set: setExtraEmpNps2, max: 150000 },
              { label: "Extra Section 80C (Old Regime)", val: extra80c, set: setExtra80c, max: 150000 },
              { label: "Extra Self NPS 80CCD(1B) (Old Regime)", val: extraNps1b, set: setExtraNps1b, max: 50000 },
              { label: "Extra Health Insurance 80D (Old Regime)", val: extra80d, set: setExtra80d, max: 75000 },
              { label: "Extra Home Loan Interest 24(b) (Old Regime)", val: extraHomeLoan, set: setExtraHomeLoan, max: 200000 },
              { label: "Extra Annual Rent Paid (Old Regime HRA)", val: extraRent, set: setExtraRent, max: 240000 },
            ].map((item) => (
              <div key={item.label} className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <Label className="mb-0">{item.label}</Label>
                  <span className="font-semibold tabular-nums text-indigo-600">{formatINR(item.val)}</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={item.max}
                  step={5000}
                  value={item.val}
                  onChange={(e) => item.set(Number(e.target.value))}
                  className="w-full accent-indigo-600 cursor-pointer"
                />
                <Input
                  type="number"
                  min={0}
                  value={item.val}
                  onChange={(e) => item.set(Number(e.target.value) || 0)}
                />
              </div>
            ))}

            <Button
              variant="outline"
              className="w-full"
              onClick={() => {
                setExtra80c(0);
                setExtra80d(0);
                setExtraNps1b(0);
                setExtraEmpNps2(0);
                setExtraHomeLoan(0);
                setExtraRent(0);
              }}
            >
              Reset Levers to Zero
            </Button>
          </CardContent>
        </Card>

        <div className="lg:col-span-7 space-y-5">
          {simResult && (
            <>
              <div className="grid gap-4 sm:grid-cols-3">
                <Card>
                  <CardHeader className="pb-1">
                    <CardDescription>Baseline Best Tax</CardDescription>
                    <CardTitle className="text-xl tabular-nums">
                      {formatINR(simResult.baseline_best_tax)}
                    </CardTitle>
                  </CardHeader>
                </Card>
                <Card>
                  <CardHeader className="pb-1">
                    <CardDescription>Simulated Best Tax</CardDescription>
                    <CardTitle className="text-xl tabular-nums text-indigo-600">
                      {formatINR(simResult.simulated_best_tax)}
                    </CardTitle>
                  </CardHeader>
                </Card>
                <Card className="border-emerald-300 dark:border-emerald-800">
                  <CardHeader className="pb-1">
                    <CardDescription>Additional Tax Saved</CardDescription>
                    <CardTitle className="text-xl tabular-nums text-emerald-600">
                      {formatINR(simResult.additional_tax_saved)}
                    </CardTitle>
                  </CardHeader>
                </Card>
              </div>

              <Card>
                <CardHeader>
                  <CardTitle>Baseline vs Simulated Liability</CardTitle>
                  <CardDescription>
                    New Regime delta: {formatINR(simResult.new_regime_delta)} • Old Regime delta: {formatINR(simResult.old_regime_delta)}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <WhatIfBarChart
                    baselineNew={simResult.baseline.new_regime.total_tax_liability}
                    baselineOld={simResult.baseline.old_regime.total_tax_liability}
                    simNew={simResult.simulated.new_regime.total_tax_liability}
                    simOld={simResult.simulated.old_regime.total_tax_liability}
                  />
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-base">
                    <Sparkles className="h-4 w-4 text-amber-500" />
                    Deterministic Tax-Saving Opportunities
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  {simResult.suggestions.length === 0 ? (
                    <p className="text-sm text-slate-500">All major statutory caps are already utilized.</p>
                  ) : (
                    simResult.suggestions.map((s) => (
                      <div
                        key={s.id}
                        className="flex items-center justify-between gap-4 rounded-xl border border-slate-200 p-3 dark:border-slate-800"
                      >
                        <div>
                          <p className="text-sm font-semibold">{s.title}</p>
                          <p className="text-xs text-slate-500">{s.description}</p>
                        </div>
                        <Badge variant="success">Save {formatINR(s.estimated_savings)}</Badge>
                      </div>
                    ))
                  )}
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
