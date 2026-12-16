"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, FileUp, Lock, ShieldCheck, AlertTriangle } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label, Select } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatINR } from "@/lib/format";
import type { ExtractedDocument } from "@/lib/tax-types";

export default function DocumentUploadPage() {
  const [docType, setDocType] = useState<"form16" | "payslip">("form16");
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadedDoc, setUploadedDoc] = useState<ExtractedDocument | null>(null);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a PDF, PNG, or JPG file first.");
      return;
    }
    setUploading(true);
    setError(null);
    try {
      const res = await api.uploadDocument(file, docType);
      setUploadedDoc(res.document);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <AppShell
      title="Document Upload"
      subtitle="Upload Form 16 PDF or monthly salary slips for structured extraction and deterministic verification"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>Upload Tax Document</CardTitle>
            <CardDescription>
              Pipeline: Secure Upload → pdfplumber Text Layer → Tesseract OCR Fallback → AI JSON Schema → Arithmetic Validation
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleUpload} className="space-y-5">
              {error && <Alert variant="danger">{error}</Alert>}

              <div>
                <Label htmlFor="docType">Document Type</Label>
                <Select
                  id="docType"
                  value={docType}
                  onChange={(e) => setDocType(e.target.value as "form16" | "payslip")}
                >
                  <option value="form16">Form 16 (Part A / Part B PDF)</option>
                  <option value="payslip">Monthly Salary Slip (PDF / Scanned Image)</option>
                </Select>
              </div>

              <div>
                <Label htmlFor="fileInput">Select File (PDF, PNG, JPG — Max 10 MB)</Label>
                <div className="rounded-xl border-2 border-dashed border-slate-300 bg-slate-50/70 p-8 text-center dark:border-slate-700 dark:bg-slate-900/60">
                  <FileUp className="mx-auto h-9 w-9 text-indigo-500 mb-3" />
                  <input
                    id="fileInput"
                    type="file"
                    accept=".pdf,.png,.jpg,.jpeg"
                    onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                    className="mx-auto block text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-indigo-600 file:px-4 file:py-2 file:text-xs file:font-semibold file:text-white hover:file:bg-indigo-700 cursor-pointer"
                  />
                  {file && (
                    <p className="mt-3 text-xs font-medium text-emerald-600 dark:text-emerald-400">
                      Selected: {file.name} ({Math.round(file.size / 1024)} KB)
                    </p>
                  )}
                </div>
              </div>

              <Button type="submit" disabled={uploading} className="w-full">
                <FileUp className="h-4 w-4" />
                {uploading ? "Extracting & Validating..." : "Upload & Run Extraction Pipeline"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <div className="lg:col-span-5 space-y-5">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Lock className="h-4 w-4 text-emerald-600" />
                Upload Security & Privacy
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-600 dark:text-slate-400">
              <p className="flex items-start gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>Files are verified by magic-byte signature, stored outside public web roots with randomized names, and auto-expire after 24 hours by default.</span>
              </p>
              <p className="flex items-start gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>SHA-256 hashing detects duplicate Form 16 or payslip uploads automatically.</span>
              </p>
              <p className="flex items-start gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>You can delete any uploaded file or wipe all data anytime in Privacy & Data Management.</span>
              </p>
            </CardContent>
          </Card>

          {uploadedDoc && (
            <Card className="border-emerald-300 dark:border-emerald-800">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="flex items-center gap-2 text-base">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                    Extraction Complete
                  </CardTitle>
                  <Badge variant="success">
                    Confidence: {Math.round(uploadedDoc.overall_confidence * 100)}%
                  </Badge>
                </div>
                <CardDescription>{uploadedDoc.filename}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="rounded-lg bg-slate-50 p-2.5 dark:bg-slate-800">
                    <span className="text-slate-500">Gross Salary</span>
                    <p className="font-bold tabular-nums mt-0.5">
                      {formatINR(Number(uploadedDoc.extracted_fields.gross_salary ?? 0))}
                    </p>
                  </div>
                  <div className="rounded-lg bg-slate-50 p-2.5 dark:bg-slate-800">
                    <span className="text-slate-500">TDS Deducted</span>
                    <p className="font-bold tabular-nums mt-0.5">
                      {formatINR(Number(uploadedDoc.extracted_fields.tds_deducted ?? 0))}
                    </p>
                  </div>
                </div>
                {uploadedDoc.validation_issues.length > 0 && (
                  <Alert variant="warning" className="text-xs">
                    <div className="flex items-center gap-1.5 font-semibold mb-1">
                      <AlertTriangle className="h-3.5 w-3.5" />
                      Validation Notices
                    </div>
                    {uploadedDoc.validation_issues.map((iss, i) => (
                      <p key={i}>• {iss.message}</p>
                    ))}
                  </Alert>
                )}
                <Link
                  href="/review"
                  className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 py-2.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Review & Correct Fields
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </AppShell>
  );
}
