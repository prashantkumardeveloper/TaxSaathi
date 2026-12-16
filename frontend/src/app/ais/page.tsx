"use client";

import React, { useEffect, useState } from "react";
import { GitCompareArrows, Plus, Trash2, Upload } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { AISResponse } from "@/lib/tax-types";

export default function AisReconciliationPage() {
  const [data, setData] = useState<AISResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [category, setCategory] = useState("FD Interest (Sec 194A)");
  const [payer, setPayer] = useState("");
  const [reported, setReported] = useState(0);
  const [declared, setDeclared] = useState(0);
  const [tdsReported, setTdsReported] = useState(0);
  const [tdsClaimed, setTdsClaimed] = useState(0);

  const loadAis = async () => {
    setLoading(true);
    try {
      const res = await api.getAis();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load AIS records");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAis();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await api.addAisRecord({
        financial_year: "FY 2026-27",
        source_category: category,
        payer_name: payer,
        reported_amount: reported,
        user_declared_amount: declared,
        tds_reported: tdsReported,
        tds_claimed: tdsClaimed,
      });
      setData(res);
      setPayer("");
      setReported(0);
      setDeclared(0);
      setTdsReported(0);
      setTdsClaimed(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add AIS entry");
    }
  };

  const handleImportFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    try {
      const res = await api.importAisFile(file);
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to import AIS file");
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteAisRecord(id);
      await loadAis();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  return (
    <AppShell
      title="AIS Reconciliation"
      subtitle="Compare user-imported AIS JSON/CSV statements against declared Form 16 and bank interest"
    >
      <Alert variant="info">
        <strong>Transparency Notice:</strong> TaxSaathi reconciles AIS from uploaded JSON/CSV files or manual entries. It does <strong>not</strong> connect directly to Income Tax Department APIs.
      </Alert>

      {error && <Alert variant="danger">{error}</Alert>}

      {loading || !data ? (
        <Skeleton className="h-80 w-full" />
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-4">
            <Card>
              <CardHeader className="pb-1">
                <CardDescription>Entries Checked</CardDescription>
                <CardTitle className="text-2xl tabular-nums">{data.summary.total_entries}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-1">
                <CardDescription>Mismatches Found</CardDescription>
                <CardTitle className="text-2xl tabular-nums text-rose-600">{data.summary.mismatch_count}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-1">
                <CardDescription>Net Income Gap</CardDescription>
                <CardTitle className="text-2xl tabular-nums text-amber-600">
                  {formatINR(data.summary.net_income_gap)}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-1">
                <CardDescription>Net TDS Gap</CardDescription>
                <CardTitle className="text-2xl tabular-nums">
                  {formatINR(data.summary.net_tds_gap)}
                </CardTitle>
              </CardHeader>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="lg:col-span-4 h-fit">
              <CardHeader>
                <CardTitle className="text-base">Import AIS File or Add Entry</CardTitle>
                <CardDescription>Upload AIS JSON/CSV export or enter a row manually</CardDescription>
              </CardHeader>
              <CardContent className="space-y-5">
                <div className="rounded-xl border border-dashed border-slate-300 p-4 text-center dark:border-slate-700">
                  <Upload className="mx-auto h-6 w-6 text-indigo-500 mb-2" />
                  <label className="text-xs font-semibold text-indigo-600 cursor-pointer hover:underline">
                    Import AIS .JSON or .CSV
                    <input type="file" accept=".json,.csv" onChange={handleImportFile} className="hidden" />
                  </label>
                </div>

                <form onSubmit={handleAdd} className="space-y-3 border-t border-slate-200 pt-4 dark:border-slate-800">
                  <div>
                    <Label>Income Category</Label>
                    <Input value={category} onChange={(e) => setCategory(e.target.value)} required />
                  </div>
                  <div>
                    <Label>Payer / Bank Name</Label>
                    <Input value={payer} onChange={(e) => setPayer(e.target.value)} placeholder="e.g., SBI Bank" required />
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <div><Label>AIS Reported (₹)</Label><Input type="number" min={0} value={reported} onChange={(e) => setReported(Number(e.target.value) || 0)} /></div>
                    <div><Label>Declared (₹)</Label><Input type="number" min={0} value={declared} onChange={(e) => setDeclared(Number(e.target.value) || 0)} /></div>
                    <div><Label>AIS TDS (₹)</Label><Input type="number" min={0} value={tdsReported} onChange={(e) => setTdsReported(Number(e.target.value) || 0)} /></div>
                    <div><Label>Claimed TDS (₹)</Label><Input type="number" min={0} value={tdsClaimed} onChange={(e) => setTdsClaimed(Number(e.target.value) || 0)} /></div>
                  </div>
                  <Button type="submit" className="w-full" size="sm">
                    <Plus className="h-4 w-4" />
                    Add AIS Comparison Row
                  </Button>
                </form>
              </CardContent>
            </Card>

            <Card className="lg:col-span-8">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <GitCompareArrows className="h-5 w-5 text-indigo-600" />
                  AIS vs Declared Reconciliation Table
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {data.items.map((item) => (
                  <div key={item.id} className="rounded-xl border border-slate-200 p-4 dark:border-slate-800 space-y-2">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <p className="font-semibold text-sm">{item.payer_name}</p>
                        <p className="text-xs text-slate-500">{item.source_category} • {item.financial_year}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge
                          variant={
                            item.status === "matched"
                              ? "success"
                              : item.status === "minor_variance"
                              ? "warning"
                              : "danger"
                          }
                        >
                          {item.status.replace("_", " ")}
                        </Badge>
                        {item.is_synthetic_demo && <Badge variant="outline">Demo</Badge>}
                        <button
                          type="button"
                          onClick={() => handleDelete(item.id)}
                          aria-label="Delete AIS row"
                          className="text-slate-400 hover:text-rose-600 p-1 cursor-pointer"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-2 text-xs tabular-nums bg-slate-50 p-2.5 rounded-lg dark:bg-slate-800/50">
                      <div><span className="text-slate-500 block">AIS Reported</span><strong>{formatINR(item.reported_amount)}</strong></div>
                      <div><span className="text-slate-500 block">Your Declared</span><strong>{formatINR(item.user_declared_amount)}</strong></div>
                      <div><span className="text-slate-500 block">Variance</span><strong className={item.income_variance !== 0 ? "text-rose-600" : ""}>{formatINR(item.income_variance)}</strong></div>
                    </div>

                    <p className="text-xs text-slate-600 dark:text-slate-400">{item.recommendation}</p>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </AppShell>
  );
}
