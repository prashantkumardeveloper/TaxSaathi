"use client";

import React, { useEffect, useState } from "react";
import { ShieldAlert, Trash2, CheckCircle2 } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { ExtractedDocument } from "@/lib/tax-types";

export default function PrivacyPage() {
  const [docs, setDocs] = useState<ExtractedDocument[]>([]);
  const [stats, setStats] = useState({ documents_count: 0, ais_records_count: 0 });
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadAll = async () => {
    try {
      const [prof, docRes] = await Promise.all([api.getProfile(), api.listDocuments()]);
      setStats(prof.storage_stats);
      setDocs(docRes.documents);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load privacy stats");
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleDeleteDoc = async (id: string) => {
    try {
      await api.deleteDocument(id);
      setStatusMsg("Document and extracted fields permanently deleted.");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete document");
    }
  };

  const handleDeleteAll = async () => {
    try {
      const res = await api.deleteAllData();
      setStatusMsg(
        `Deleted ${res.deleted_documents} documents, ${res.deleted_ais_records} AIS records, and ${res.deleted_calculation_history} calculation runs.`
      );
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to wipe user data");
    }
  };

  return (
    <AppShell
      title="Privacy & Data Management"
      subtitle="Control document retention, inspect stored uploads, and permanently erase your data"
    >
      {error && <Alert variant="danger">{error}</Alert>}
      {statusMsg && <Alert variant="success">{statusMsg}</Alert>}

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5 h-fit">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldAlert className="h-5 w-5 text-rose-600" />
              Data Controls & Security Posture
            </CardTitle>
            <CardDescription>
              Currently stored: {stats.documents_count} documents • {stats.ais_records_count} AIS entries
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 text-xs text-slate-600 dark:text-slate-400">
            <ul className="space-y-2">
              <li className="flex items-start gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>Uploaded PDFs/images are stored in a private server directory outside public static roots.</span>
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>Automatic expiry purges expired uploads on listing or scheduled cleanup.</span>
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>No real personal tax documents exist in the repository; demo records are strictly synthetic.</span>
              </li>
            </ul>

            <Button variant="destructive" onClick={handleDeleteAll} className="w-full">
              <Trash2 className="h-4 w-4" />
              Delete All My Documents & Tax Data
            </Button>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>Stored Documents ({docs.length})</CardTitle>
            <CardDescription>Delete individual files from disk and database</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {docs.length === 0 ? (
              <p className="text-sm text-slate-500 py-4">No stored documents found.</p>
            ) : (
              docs.map((d) => (
                <div
                  key={d.id}
                  className="flex items-center justify-between rounded-xl border border-slate-200 p-3 dark:border-slate-800"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium">{d.filename}</p>
                    <p className="text-xs text-slate-500">
                      {d.document_type.toUpperCase()} • {Math.round(d.file_size_bytes / 1024)} KB • Expires:{" "}
                      {d.expires_at ? new Date(d.expires_at).toLocaleDateString() : "N/A"}
                    </p>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => handleDeleteDoc(d.id)}>
                    <Trash2 className="h-3.5 w-3.5 text-rose-600" />
                    Delete
                  </Button>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
