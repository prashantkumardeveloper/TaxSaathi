"use client";

import React from "react";
import { Code2, ExternalLink, HelpCircle, Mail, Phone, ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DEVELOPER_CONFIG } from "@/config/developer";

export default function AboutSupportPage() {
  const faqs = [
    {
      q: "Does AI decide my final income tax amount?",
      a: "No. AI is used strictly to propose structured JSON field values from uploaded Form 16 or salary slip text. All tax slabs, rebates (Sec 87A), marginal relief, surcharges, HRA, and cess are computed deterministically by audited Python code.",
    },
    {
      q: "Can I use TaxSaathi without a paid OpenAI or Gemini API key?",
      a: "Yes. TaxSaathi runs in zero-key demo mode out of the box using deterministic PDF/regex parsing and synthetic demo profiles.",
    },
    {
      q: "Does AIS Reconciliation connect directly to the Income Tax Portal?",
      a: "No. TaxSaathi does not impersonate or connect to government APIs. You import your own AIS JSON/CSV export or enter rows manually to compare against declared figures.",
    },
    {
      q: "Which financial year rules are implemented?",
      a: "FY 2026-27 (AY 2027-28 under the Income-tax Act, 2025 & Budget 2026-27, including ₹75,000 New Regime standard deduction and ₹12L/₹12.75L 87A threshold) plus FY 2025-26 for comparison.",
    },
  ];

  return (
    <AppShell
      title="About, Help & Support"
      subtitle="Architecture principles, verified FY 2026-27 references, FAQs, and developer contact"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-6">
          <CardHeader>
            <Badge variant="info" className="w-fit mb-2">
              <Code2 className="h-3 w-3" />
              Developer Information
            </Badge>
            <CardTitle>About the Developer</CardTitle>
            <CardDescription>Centralized attribution & direct support channels</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4">
              <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-indigo-600 text-lg font-bold text-white">
                PK
              </div>
              <div>
                <h3 className="text-lg font-bold">{DEVELOPER_CONFIG.developerName}</h3>
                <p className="text-sm text-indigo-600 dark:text-indigo-400">{DEVELOPER_CONFIG.role}</p>
              </div>
            </div>

            <div className="space-y-2.5 text-sm">
              <a
                href={DEVELOPER_CONFIG.emailHref}
                className="flex items-center gap-2.5 rounded-lg border border-slate-200 p-3 hover:border-indigo-400 dark:border-slate-700"
              >
                <Mail className="h-4 w-4 text-indigo-600" />
                <span>{DEVELOPER_CONFIG.email}</span>
              </a>
              <a
                href={DEVELOPER_CONFIG.mobileHref}
                className="flex items-center gap-2.5 rounded-lg border border-slate-200 p-3 hover:border-indigo-400 dark:border-slate-700"
              >
                <Phone className="h-4 w-4 text-emerald-600" />
                <span>{DEVELOPER_CONFIG.mobile}</span>
              </a>
              <a
                href={DEVELOPER_CONFIG.githubRepoUrl}
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between rounded-lg border border-slate-200 p-3 hover:border-indigo-400 dark:border-slate-700"
              >
                <span>GitHub Repository ({DEVELOPER_CONFIG.githubUsername}/TaxSaathi)</span>
                <ExternalLink className="h-4 w-4 text-slate-400" />
              </a>
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-emerald-600" />
              Planning Estimate Disclaimer & Sources
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm text-slate-600 dark:text-slate-400">
            <p>
              TaxSaathi is an educational and financial planning tool for Indian salaried employees and freelancers. Estimates are not formal tax filing advice.
            </p>
            <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800/60 space-y-2 text-xs">
              <p className="font-semibold text-slate-800 dark:text-slate-200">Official Reference Portals:</p>
              <ul className="space-y-1">
                <li>• <a href="https://www.incometax.gov.in/iec/foportal/" target="_blank" rel="noreferrer" className="text-indigo-600 hover:underline">Income Tax e-Filing Portal (incometax.gov.in)</a></li>
                <li>• <a href="https://incometaxindia.gov.in/" target="_blank" rel="noreferrer" className="text-indigo-600 hover:underline">Income Tax Department Acts & Rules (incometaxindia.gov.in)</a></li>
                <li>• <a href="https://www.indiabudget.gov.in/" target="_blank" rel="noreferrer" className="text-indigo-600 hover:underline">Union Budget Portal (indiabudget.gov.in)</a></li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <HelpCircle className="h-5 w-5 text-indigo-600" />
            Frequently Asked Questions
          </CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-2">
          {faqs.map((f) => (
            <div key={f.q} className="rounded-xl border border-slate-200 p-4 dark:border-slate-800 space-y-1.5">
              <h4 className="text-sm font-semibold">{f.q}</h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{f.a}</p>
            </div>
          ))}
        </CardContent>
      </Card>
    </AppShell>
  );
}
