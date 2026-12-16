"use client";

import React, { useEffect, useState } from "react";
import { CalendarClock, CheckCircle2, Clock } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { DeadlineItem } from "@/lib/tax-types";

export default function DeadlinesPage() {
  const [deadlines, setDeadlines] = useState<DeadlineItem[]>([]);
  const [filter, setFilter] = useState<"all" | "upcoming" | "completed">("all");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getDeadlines("FY 2026-27")
      .then((res) => setDeadlines(res.deadlines))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load deadlines"));
  }, []);

  const toggleStatus = (id: string) => {
    setDeadlines((prev) =>
      prev.map((d) =>
        d.id === id ? { ...d, status: d.status === "completed" ? "upcoming" : "completed" } : d
      )
    );
  };

  const filtered = deadlines.filter((d) => (filter === "all" ? true : d.status === filter));

  return (
    <AppShell
      title="Tax Deadline Planner"
      subtitle="FY 2026-27 (AY 2027-28) Advance Tax, Investment Proof, and ITR Filing Reminders"
    >
      {error && <Alert variant="danger">{error}</Alert>}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex gap-2">
          {(["all", "upcoming", "completed"] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setFilter(tab)}
              className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold capitalize cursor-pointer ${
                filter === tab
                  ? "bg-indigo-600 text-white"
                  : "border border-slate-200 bg-white text-slate-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
        <Badge variant="info">
          <CalendarClock className="h-3.5 w-3.5" />
          Salaried ITR Due Date: 31 July 2027
        </Badge>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {filtered.map((item) => (
          <Card key={item.id}>
            <CardHeader className="pb-2">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <CardTitle className="text-sm">{item.title}</CardTitle>
                  <CardDescription className="text-xs mt-1">{item.category}</CardDescription>
                </div>
                <Badge variant={item.status === "completed" ? "success" : item.priority === "high" ? "danger" : "warning"}>
                  {item.due_date}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="flex items-center justify-between gap-3 pt-2">
              <p className="text-xs text-slate-500">{item.applicability}</p>
              <button
                type="button"
                onClick={() => toggleStatus(item.id)}
                className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium hover:bg-slate-50 dark:border-slate-700 dark:hover:bg-slate-800 cursor-pointer"
              >
                {item.status === "completed" ? (
                  <>
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" /> Done
                  </>
                ) : (
                  <>
                    <Clock className="h-3.5 w-3.5 text-amber-500" /> Mark Done
                  </>
                )}
              </button>
            </CardContent>
          </Card>
        ))}
      </div>
    </AppShell>
  );
}
