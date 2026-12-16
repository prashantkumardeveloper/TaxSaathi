"use client";

import React, { useEffect, useState } from "react";
import { Download, FileJson, FileText } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { TaxComparisonResult } from "@/lib/tax-types";

export default function TaxReportsPage() {
  const { taxInput, isDemoMode } = useTaxSession();
  const [taxpayerName, setTaxpayerName] = useState("Aarav Sharma (Synthetic Demo)");
  const [comparison, setComparison] = useState<TaxComparisonResult | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .calculateTax(taxInput)
      .then(setComparison)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to prepare report"));
  }, [taxInput]);

  const handleDownloadPdf = async () => {
    setDownloading(true);
    setError(null);
    try {
      const blob = await api.downloadOnePagePdf(taxpayerName, taxInput, isDemoMode);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "TaxSaathi_OnePage_Summary.pdf";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "PDF download failed");
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadJson = () => {
    if (!comparison) return;
    const blob = new Blob([JSON.stringify({ taxpayerName, taxInput, comparison }, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "TaxSaathi_Summary.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <AppShell
      title="Tax Reports"
      subtitle="Generate and download your one-page PDF executive tax summary or structured JSON snapshot"
    >
      {error && <Alert variant="danger">{error}</Alert>}

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5 h-fit">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-indigo-600" />
              One-Page Tax Summary Export
            </CardTitle>
            <CardDescription>
              Includes Old vs New regime breakdown, AIS reconciliation snapshot, official rule metadata, and disclaimer.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Taxpayer Name on Report</Label>
              <Input value={taxpayerName} onChange={(e) => setTaxpayerName(e.target.value)} />
            </div>
            <div className="flex flex-col gap-2.5">
              <Button onClick={handleDownloadPdf} disabled={downloading}>
                <Download className="h-4 w-4" />
                {downloading ? "Generating A4 PDF..." : "Download One-Page PDF Summary"}
              </Button>
              <Button variant="outline" onClick={handleDownloadJson} disabled={!comparison}>
                <FileJson className="h-4 w-4" />
                Export JSON Calculation Snapshot
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Executive Preview</CardTitle>
              {isDemoMode && <Badge variant="warning">Synthetic Demo Report</Badge>}
            </div>
            <CardDescription>{taxpayerName} • {taxInput.financial_year}</CardDescription>
          </CardHeader>
          <CardContent>
            {comparison ? (
              <div className="space-y-4 text-sm">
                <div className="rounded-xl bg-emerald-50 p-4 border border-emerald-200 dark:bg-emerald-950/30 dark:border-emerald-800">
                  <p className="font-semibold text-emerald-800 dark:text-emerald-300">
                    Recommended: {comparison.recommended_regime.toUpperCase()} TAX REGIME (Savings: {formatINR(comparison.tax_savings)})
                  </p>
                </div>
                <div className="grid grid-cols-2 gap-3 tabular-nums">
                  <div className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                    <p className="text-xs text-slate-500">New Regime Total Tax</p>
                    <p className="text-lg font-bold mt-1">{formatINR(comparison.new_regime.total_tax_liability)}</p>
                  </div>
                  <div className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                    <p className="text-xs text-slate-500">Old Regime Total Tax</p>
                    <p className="text-lg font-bold mt-1">{formatINR(comparison.old_regime.total_tax_liability)}</p>
                  </div>
                </div>
                <p className="text-xs text-slate-500">{comparison.disclaimer}</p>
              </div>
            ) : (
              <p className="text-sm text-slate-500">Loading preview...</p>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
