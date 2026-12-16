"use client";

import React, { useEffect, useState } from "react";
import { Home, CheckCircle2 } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Select } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { HRAResponse } from "@/lib/tax-types";

export default function HRACalculatorPage() {
  const { taxInput, setTaxInput } = useTaxSession();
  const [basic, setBasic] = useState(taxInput.basic_salary);
  const [da, setDa] = useState(taxInput.da);
  const [hra, setHra] = useState(taxInput.hra_received);
  const [rent, setRent] = useState(taxInput.rent_paid);
  const [cityType, setCityType] = useState<"metro" | "non_metro">(taxInput.city_type);
  const [res, setRes] = useState<HRAResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const calculate = async () => {
    setError(null);
    try {
      const out = await api.calculateHra({
        basic_salary: basic,
        da,
        hra_received: hra,
        actual_rent_paid: rent,
        city_type: cityType,
      });
      setRes(out);
      setTaxInput((prev) => ({
        ...prev,
        basic_salary: basic,
        da,
        hra_received: hra,
        rent_paid: rent,
        city_type: cityType,
      }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "HRA calculation failed");
    }
  };

  useEffect(() => {
    calculate();
  }, []);

  return (
    <AppShell
      title="HRA Exemption Calculator"
      subtitle="Section 10(13A) / Rule 2A statutory minimum-of-three calculation for Old Tax Regime"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Home className="h-5 w-5 text-indigo-600" />
              Annual Salary & Rent Inputs
            </CardTitle>
            <CardDescription>Enter annual amounts in INR (₹)</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {error && <Alert variant="danger">{error}</Alert>}
            <div>
              <Label>Annual Basic Salary (₹)</Label>
              <Input type="number" min={0} value={basic} onChange={(e) => setBasic(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>Dearness Allowance (DA) (₹)</Label>
              <Input type="number" min={0} value={da} onChange={(e) => setDa(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>Annual HRA Received (₹)</Label>
              <Input type="number" min={0} value={hra} onChange={(e) => setHra(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>Annual Rent Paid (₹)</Label>
              <Input type="number" min={0} value={rent} onChange={(e) => setRent(Number(e.target.value) || 0)} />
            </div>
            <div>
              <Label>City Tier</Label>
              <Select value={cityType} onChange={(e) => setCityType(e.target.value as "metro" | "non_metro")}>
                <option value="metro">Metro (Delhi, Mumbai, Kolkata, Chennai — 50%)</option>
                <option value="non_metro">Non-Metro (Other Cities — 40%)</option>
              </Select>
            </div>
            <Button onClick={calculate} className="w-full">
              Calculate HRA Exemption
            </Button>
          </CardContent>
        </Card>

        <div className="lg:col-span-7 space-y-5">
          {res && (
            <>
              <Card className="border-emerald-300 dark:border-emerald-800">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle>Statutory HRA Exemption Result</CardTitle>
                    <Badge variant="success">Old Regime Eligible</Badge>
                  </div>
                </CardHeader>
                <CardContent className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-xl bg-emerald-50 p-4 dark:bg-emerald-950/40">
                    <p className="text-xs text-emerald-700 dark:text-emerald-300">Exempt HRA (Tax-Free)</p>
                    <p className="text-3xl font-bold tabular-nums text-emerald-700 dark:text-emerald-300 mt-1">
                      {formatINR(res.exempt_hra)}
                    </p>
                  </div>
                  <div className="rounded-xl bg-slate-100 p-4 dark:bg-slate-800">
                    <p className="text-xs text-slate-500">Taxable HRA Portion</p>
                    <p className="text-3xl font-bold tabular-nums mt-1">
                      {formatINR(res.taxable_hra)}
                    </p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Rule 2A Three-Condition Breakdown</CardTitle>
                  <CardDescription>
                    Lowest of the three limits is exempt. Limiting factor: <strong>{res.limiting_factor}</strong>
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  {[
                    {
                      label: "1. Actual HRA Received",
                      val: res.rule_actual_hra,
                    },
                    {
                      label: `2. ${Math.round(res.metro_percent * 100)}% of (Basic + DA)`,
                      val: res.rule_percent_of_salary,
                    },
                    {
                      label: "3. Rent Paid minus 10% of (Basic + DA)",
                      val: res.rule_rent_minus_10_pct,
                    },
                  ].map((item) => {
                    const isMin = item.val === res.exempt_hra;
                    return (
                      <div
                        key={item.label}
                        className={`flex items-center justify-between rounded-xl border p-3.5 text-sm ${
                          isMin
                            ? "border-emerald-400 bg-emerald-50/50 dark:border-emerald-700 dark:bg-emerald-950/30"
                            : "border-slate-200 dark:border-slate-800"
                        }`}
                      >
                        <span className="flex items-center gap-2 font-medium">
                          {isMin && <CheckCircle2 className="h-4 w-4 text-emerald-600" />}
                          {item.label}
                        </span>
                        <span className="font-bold tabular-nums">{formatINR(item.val)}</span>
                      </div>
                    );
                  })}
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
