"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertTriangle, CheckCircle2, FileCheck2, Save, Trash2, ArrowRight } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import type { ExtractedDocument } from "@/lib/tax-types";

const EDITABLE_NUMERIC_FIELDS = [
  { key: "basic_salary", label: "Basic Salary (₹)" },
  { key: "da", label: "Dearness Allowance (₹)" },
  { key: "hra_received", label: "HRA Received (₹)" },
  { key: "special_allowance", label: "Special Allowance (₹)" },
  { key: "bonus_and_variable", label: "Bonus & Variable (₹)" },
  { key: "gross_salary", label: "Gross Salary (₹)" },
  { key: "professional_tax", label: "Professional Tax (₹)" },
  { key: "section_80c", label: "Section 80C (₹)" },
  { key: "section_80d_self", label: "Section 80D (₹)" },
  { key: "section_80ccd1b_nps", label: "Self NPS 80CCD(1B) (₹)" },
  { key: "section_80ccd2_employer_nps", label: "Employer NPS 80CCD(2) (₹)" },
  { key: "rent_paid", label: "Annual Rent Paid (₹)" },
  { key: "tds_deducted", label: "TDS Deducted (₹)" },
];

export default function ExtractedReviewPage() {
  const router = useRouter();
  const { setTaxInput, setIsDemoMode } = useTaxSession();
  const [docs, setDocs] = useState<ExtractedDocument[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [formFields, setFormFields] = useState<Record<string, string | number>>({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadDocs = async () => {
    setLoading(true);
    try {
      const res = await api.listDocuments();
      setDocs(res.documents);
      if (res.documents.length > 0) {
        const first = res.documents[0];
        setSelectedId(first.id);
        setFormFields(first.extracted_fields);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load documents");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const selectedDoc = docs.find((d) => d.id === selectedId) ?? null;

  const handleSelect = (doc: ExtractedDocument) => {
    setSelectedId(doc.id);
    setFormFields(doc.extracted_fields);
    setMessage(null);
  };

  const handleSaveCorrections = async () => {
    if (!selectedDoc) return;
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const res = await api.reviewDocument(selectedDoc.id, formFields);
      setDocs((prev) => prev.map((d) => (d.id === selectedDoc.id ? res.document : d)));
      setFormFields(res.document.extracted_fields);
      setMessage("Corrections saved & re-validated deterministically.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save corrections");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      const remaining = docs.filter((d) => d.id !== docId);
      setDocs(remaining);
      if (remaining.length > 0) {
        setSelectedId(remaining[0].id);
        setFormFields(remaining[0].extracted_fields);
      } else {
        setSelectedId("");
        setFormFields({});
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  const applyToCalculator = () => {
    setIsDemoMode(Boolean(selectedDoc?.is_synthetic_demo));
    setTaxInput((prev) => ({
      ...prev,
      basic_salary: Number(formFields.basic_salary ?? prev.basic_salary),
      da: Number(formFields.da ?? 0),
      hra_received: Number(formFields.hra_received ?? 0),
      special_allowance: Number(formFields.special_allowance ?? 0),
      bonus_and_variable: Number(formFields.bonus_and_variable ?? 0),
      professional_tax: Number(formFields.professional_tax ?? 0),
      section_80c: Number(formFields.section_80c ?? 0),
      section_80d_self: Number(formFields.section_80d_self ?? 0),
      section_80ccd1b_nps: Number(formFields.section_80ccd1b_nps ?? 0),
      section_80ccd2_employer_nps: Number(formFields.section_80ccd2_employer_nps ?? 0),
      rent_paid: Number(formFields.rent_paid ?? 0),
      tds_already_paid: Number(formFields.tds_deducted ?? 0),
    }));
    router.push("/calculator");
  };

  return (
    <AppShell
      title="Extracted Data Review"
      subtitle="Verify AI-extracted fields, inspect confidence scores, fix arithmetic warnings, and push values to the tax engine"
    >
      {error && <Alert variant="danger">{error}</Alert>}
      {message && <Alert variant="success">{message}</Alert>}

      {loading ? (
        <Skeleton className="h-72 w-full" />
      ) : docs.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center space-y-3">
            <FileCheck2 className="mx-auto h-10 w-10 text-slate-400" />
            <h3 className="text-base font-semibold">No documents uploaded yet</h3>
            <p className="text-sm text-slate-500">
              Upload a Form 16 PDF or salary slip to review extracted figures here.
            </p>
            <Button onClick={() => router.push("/upload")}>Go to Document Upload</Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Document List */}
          <Card className="lg:col-span-4 h-fit">
            <CardHeader>
              <CardTitle>Documents ({docs.length})</CardTitle>
              <CardDescription>Select a document to inspect & edit</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {docs.map((doc) => (
                <div
                  key={doc.id}
                  onClick={() => handleSelect(doc)}
                  className={`rounded-xl border p-3 cursor-pointer transition-colors ${
                    doc.id === selectedId
                      ? "border-indigo-500 bg-indigo-50/50 dark:bg-indigo-950/30"
                      : "border-slate-200 hover:border-slate-300 dark:border-slate-800"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold">{doc.filename}</p>
                      <p className="text-xs text-slate-500 capitalize">
                        {doc.document_type} • {doc.extraction_method}
                      </p>
                    </div>
                    <button
                      type="button"
                      aria-label={`Delete ${doc.filename}`}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(doc.id);
                      }}
                      className="text-slate-400 hover:text-rose-600 p-1"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    <Badge variant={doc.overall_confidence >= 0.8 ? "success" : "warning"}>
                      {Math.round(doc.overall_confidence * 100)}% conf.
                    </Badge>
                    {doc.is_synthetic_demo && <Badge variant="warning">Synthetic Demo</Badge>}
                    {doc.is_duplicate && <Badge variant="danger">Duplicate</Badge>}
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Editable Review Form */}
          {selectedDoc && (
            <Card className="lg:col-span-8">
              <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                    {selectedDoc.filename}
                  </CardTitle>
                  <CardDescription>
                    Status: <span className="font-medium capitalize">{selectedDoc.status}</span> • Extraction Method: {selectedDoc.extraction_method}
                  </CardDescription>
                </div>
                <Button onClick={applyToCalculator} size="sm">
                  Use in Tax Calculator
                  <ArrowRight className="h-3.5 w-3.5" />
                </Button>
              </CardHeader>

              <CardContent className="space-y-5">
                {selectedDoc.missing_fields.length > 0 && (
                  <Alert variant="warning" className="text-xs">
                    <strong>Missing Critical Fields:</strong> {selectedDoc.missing_fields.join(", ")}
                  </Alert>
                )}

                {selectedDoc.validation_issues.length > 0 && (
                  <Alert variant="warning" className="space-y-1 text-xs">
                    <div className="flex items-center gap-1.5 font-semibold">
                      <AlertTriangle className="h-4 w-4" />
                      Deterministic Validation Checks
                    </div>
                    {selectedDoc.validation_issues.map((iss, idx) => (
                      <p key={idx}>• [{iss.severity.toUpperCase()}] {iss.message}</p>
                    ))}
                  </Alert>
                )}

                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <Label>Employer Name</Label>
                    <Input
                      value={String(formFields.employer_name ?? "")}
                      onChange={(e) =>
                        setFormFields((p) => ({ ...p, employer_name: e.target.value }))
                      }
                    />
                  </div>
                  <div>
                    <Label>Financial Year</Label>
                    <Input
                      value={String(formFields.financial_year ?? "FY 2026-27")}
                      onChange={(e) =>
                        setFormFields((p) => ({ ...p, financial_year: e.target.value }))
                      }
                    />
                  </div>

                  {EDITABLE_NUMERIC_FIELDS.map((f) => {
                    const conf = selectedDoc.field_confidences?.[f.key];
                    return (
                      <div key={f.key}>
                        <div className="flex items-center justify-between mb-1">
                          <Label className="mb-0">{f.label}</Label>
                          {typeof conf === "number" && (
                            <span
                              className={`text-[11px] font-medium ${
                                conf >= 0.85
                                  ? "text-emerald-600"
                                  : conf >= 0.6
                                  ? "text-amber-600"
                                  : "text-rose-600"
                              }`}
                            >
                              {Math.round(conf * 100)}%
                            </span>
                          )}
                        </div>
                        <Input
                          type="number"
                          min={0}
                          value={Number(formFields[f.key] ?? 0)}
                          onChange={(e) =>
                            setFormFields((p) => ({
                              ...p,
                              [f.key]: Number(e.target.value) || 0,
                            }))
                          }
                        />
                      </div>
                    );
                  })}
                </div>

                {selectedDoc.raw_text_preview && (
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950">
                    <p className="text-xs font-semibold text-slate-500 mb-1">Extracted Raw Text Preview</p>
                    <pre className="whitespace-pre-wrap text-[11px] font-mono text-slate-600 dark:text-slate-400 max-h-36 overflow-y-auto">
                      {selectedDoc.raw_text_preview}
                    </pre>
                  </div>
                )}

                <div className="flex flex-wrap gap-3">
                  <Button onClick={handleSaveCorrections} disabled={saving}>
                    <Save className="h-4 w-4" />
                    {saving ? "Saving..." : "Save Verified Corrections"}
                  </Button>
                  <Button variant="outline" onClick={applyToCalculator}>
                    Calculate Tax With These Values
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </AppShell>
  );
}
