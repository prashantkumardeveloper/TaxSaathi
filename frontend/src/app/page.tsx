"use client";

import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  Calculator,
  CheckCircle2,
  FileSearch,
  GitCompareArrows,
  Mail,
  Phone,
  Scale,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  UserCheck,
  Code2,
} from "lucide-react";
import { DEVELOPER_CONFIG } from "@/config/developer";
import { Footer } from "@/components/layout/Footer";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function LandingPage() {
  const features = [
    {
      icon: FileSearch,
      title: "Form 16 & Payslip Extraction",
      desc: "Upload PDF or scanned slips. Uses pdfplumber + Tesseract OCR fallback + structured JSON schema with field-level confidence scores.",
    },
    {
      icon: Scale,
      title: "Deterministic FY 2026-27 Engine",
      desc: "Pure Python tax engine verifying New Regime (₹12.75L tax-free salaried threshold), 87A marginal relief, surcharge caps, and Old Regime deductions.",
    },
    {
      icon: Calculator,
      title: "HRA & What-if Simulator",
      desc: "Test Section 10(13A) HRA limits and simulate extra 80C, 80D, NPS 80CCD(1B)/(2), and Home Loan Section 24(b) impact in real time.",
    },
    {
      icon: TrendingUp,
      title: "Monthly TDS Projection",
      desc: "Track April–March TDS deducted YTD, calculate exact remaining monthly deduction, and spot year-end refunds early.",
    },
    {
      icon: GitCompareArrows,
      title: "AIS Mismatch Reconciliation",
      desc: "Import AIS JSON/CSV data to detect unreported savings/FD interest or dividend gaps before ITR filing.",
    },
    {
      icon: ShieldCheck,
      title: "Privacy-First Architecture",
      desc: "Automatic upload expiry, non-public storage, instant 1-click data deletion, and zero real taxpayer PII in the repo.",
    },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100 flex flex-col">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/85 backdrop-blur-md dark:border-slate-800 dark:bg-slate-950/85">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">
          <Link href="/" className="flex items-center gap-2.5 font-bold tracking-tight">
            <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-xs font-bold text-white">
              TS
            </span>
            <span className="text-lg">{DEVELOPER_CONFIG.projectName}</span>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600 dark:text-slate-300">
            <a href="#features" className="hover:text-indigo-600">Features</a>
            <a href="#developer" className="hover:text-indigo-600">Developer</a>
            <a href="#contact" className="hover:text-indigo-600">Contact & Support</a>
            <Link href="/about" className="hover:text-indigo-600">Help</Link>
          </nav>

          <div className="flex items-center gap-3">
            <Link
              href="/auth"
              className="hidden sm:inline-flex items-center rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900"
            >
              Sign In
            </Link>
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-indigo-700"
            >
              Launch Demo
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-200/80 bg-gradient-to-b from-white via-indigo-50/30 to-slate-50 py-16 sm:py-24 dark:border-slate-800 dark:from-slate-950 dark:via-indigo-950/20 dark:to-slate-950">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid gap-12 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-7 space-y-6">
              <Badge variant="info" className="px-3 py-1">
                <Sparkles className="h-3.5 w-3.5" />
                FY 2026-27 (AY 2027-28) • Income-tax Act, 2025 Ready
              </Badge>
              <h1 className="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl lg:text-6xl dark:text-white leading-[1.1]">
                {DEVELOPER_CONFIG.tagline}
              </h1>
              <p className="max-w-2xl text-base sm:text-lg text-slate-600 dark:text-slate-300 leading-relaxed">
                Upload Form 16 or monthly salary slips, verify AI-extracted components with confidence scores, compare Old vs New Tax Regimes deterministically, project TDS, and catch AIS mismatches early.
              </p>

              <div className="flex flex-wrap items-center gap-3 pt-2">
                <Link
                  href="/dashboard"
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-semibold text-white shadow-md hover:bg-indigo-700 transition-colors"
                >
                  Explore Interactive Demo
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/upload"
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-6 py-3.5 text-sm font-semibold text-slate-800 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
                >
                  Upload Form 16 PDF
                </Link>
              </div>

              <div className="flex flex-wrap items-center gap-x-6 gap-y-2 pt-3 text-xs text-slate-500 dark:text-slate-400">
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                  ₹12.75L Zero-Tax Salaried Threshold Verified
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                  Works Without Paid AI Key
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                  Deterministic Python Math
                </span>
              </div>
            </div>

            {/* Executive Snapshot Card */}
            <div className="lg:col-span-5">
              <Card className="border-slate-200/90 shadow-xl dark:border-slate-800 overflow-hidden">
                <div className="bg-slate-900 px-5 py-4 text-white flex items-center justify-between">
                  <div>
                    <p className="text-[11px] uppercase tracking-wider text-indigo-300 font-semibold">
                      Synthetic Demo Snapshot • FY 2026-27
                    </p>
                    <p className="text-base font-bold mt-0.5">Aarav Sharma (₹18.99L Gross)</p>
                  </div>
                  <Badge variant="success">Save ₹25,980</Badge>
                </div>
                <CardContent className="p-5 space-y-4">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="rounded-lg border border-indigo-200 bg-indigo-50/70 p-3 dark:border-indigo-800 dark:bg-indigo-950/40">
                      <p className="text-xs text-slate-500 dark:text-slate-400">New Regime (Default)</p>
                      <p className="text-xl font-bold tabular-nums text-indigo-700 dark:text-indigo-300 mt-1">
                        ₹1,56,420
                      </p>
                      <p className="text-[11px] text-emerald-600 font-medium mt-0.5">Recommended</p>
                    </div>
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/50">
                      <p className="text-xs text-slate-500 dark:text-slate-400">Old Regime</p>
                      <p className="text-xl font-bold tabular-nums text-slate-800 dark:text-slate-200 mt-1">
                        ₹1,82,400
                      </p>
                      <p className="text-[11px] text-slate-500 mt-0.5">With HRA + 80C + 80D</p>
                    </div>
                  </div>
                  <div className="rounded-lg border border-amber-200 bg-amber-50/70 p-3 text-xs text-amber-900 dark:border-amber-800/60 dark:bg-amber-950/30 dark:text-amber-200">
                    <strong>AIS Alert:</strong> ₹14,200 FD interest variance detected in synthetic bank AIS import.
                  </div>
                  <Link
                    href="/compare"
                    className="flex w-full items-center justify-center gap-2 rounded-lg bg-slate-900 py-2.5 text-xs font-semibold text-white hover:bg-slate-800 dark:bg-indigo-600 dark:hover:bg-indigo-700"
                  >
                    Open Full Regime Comparison
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-16 sm:py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 space-y-10">
          <div className="max-w-2xl">
            <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
              Built for Indian salaried employees, first-jobbers, and freelancers
            </h2>
            <p className="mt-2 text-slate-600 dark:text-slate-400">
              AI assists with extracting messy Form 16 and salary slip fields — deterministic Python rules verify every slab, rebate, surcharge, and cess.
            </p>
          </div>

          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((f) => {
              const Icon = f.icon;
              return (
                <Card key={f.title} className="hover:border-indigo-300 dark:hover:border-indigo-700 transition-colors">
                  <CardHeader>
                    <div className="mb-3 inline-flex h-10 w-10 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600 dark:bg-indigo-950 dark:text-indigo-400">
                      <Icon className="h-5 w-5" />
                    </div>
                    <CardTitle>{f.title}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                      {f.desc}
                    </p>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Developer / Created By & About the Developer Section */}
      <section
        id="developer"
        className="border-t border-slate-200 bg-white py-16 dark:border-slate-800 dark:bg-slate-900/50"
      >
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid gap-8 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <Badge variant="info" className="w-fit mb-2">
                  <Code2 className="h-3 w-3" />
                  Developer / Created By
                </Badge>
                <CardTitle className="text-xl">About the Developer</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-indigo-600 text-lg font-bold text-white">
                    PK
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                      {DEVELOPER_CONFIG.developerName}
                    </h3>
                    <p className="text-sm text-indigo-600 dark:text-indigo-400 font-medium">
                      {DEVELOPER_CONFIG.role}
                    </p>
                    <p className="mt-2 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                      Designed and engineered {DEVELOPER_CONFIG.projectName} to give every salaried Indian transparent, deterministic FY 2026-27 tax clarity without opaque spreadsheets or hidden fees.
                    </p>
                  </div>
                </div>
                <div className="grid gap-3 sm:grid-cols-2 pt-2">
                  <a
                    href={DEVELOPER_CONFIG.emailHref}
                    className="flex items-center gap-2.5 rounded-lg border border-slate-200 p-3 text-sm hover:border-indigo-400 dark:border-slate-700"
                  >
                    <Mail className="h-4 w-4 text-indigo-600 shrink-0" />
                    <span className="truncate font-medium">{DEVELOPER_CONFIG.email}</span>
                  </a>
                  <a
                    href={DEVELOPER_CONFIG.mobileHref}
                    className="flex items-center gap-2.5 rounded-lg border border-slate-200 p-3 text-sm hover:border-indigo-400 dark:border-slate-700"
                  >
                    <Phone className="h-4 w-4 text-emerald-600 shrink-0" />
                    <span className="font-medium">{DEVELOPER_CONFIG.mobile}</span>
                  </a>
                </div>
              </CardContent>
            </Card>

            {/* Contact & Support Section */}
            <Card id="contact">
              <CardHeader>
                <Badge variant="success" className="w-fit mb-2">
                  <UserCheck className="h-3 w-3" />
                  Contact & Support
                </Badge>
                <CardTitle className="text-xl">Need Help or Found a Bug?</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                  Reach out directly to the developer for feature suggestions, tax rule feedback, document parsing questions, or enterprise deployment inquiries.
                </p>
                <div className="space-y-2.5 rounded-xl bg-slate-50 p-4 text-sm dark:bg-slate-800/60">
                  <div className="flex justify-between gap-4">
                    <span className="text-slate-500">Maintainer</span>
                    <span className="font-semibold">{DEVELOPER_CONFIG.developerName}</span>
                  </div>
                  <div className="flex justify-between gap-4">
                    <span className="text-slate-500">Direct Email</span>
                    <a href={DEVELOPER_CONFIG.emailHref} className="font-medium text-indigo-600 hover:underline dark:text-indigo-400">
                      {DEVELOPER_CONFIG.email}
                    </a>
                  </div>
                  <div className="flex justify-between gap-4">
                    <span className="text-slate-500">Phone / WhatsApp</span>
                    <a href={DEVELOPER_CONFIG.mobileHref} className="font-medium text-indigo-600 hover:underline dark:text-indigo-400">
                      {DEVELOPER_CONFIG.mobile}
                    </a>
                  </div>
                  <div className="flex justify-between gap-4">
                    <span className="text-slate-500">Support Window</span>
                    <span className="font-medium">{DEVELOPER_CONFIG.supportHours}</span>
                  </div>
                </div>
                <div className="flex gap-3">
                  <Link
                    href="/about"
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold hover:bg-slate-50 dark:border-slate-700 dark:hover:bg-slate-800"
                  >
                    Visit Help & FAQ
                  </Link>
                  <Link
                    href="/dashboard"
                    className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                  >
                    Open Tax Dashboard
                  </Link>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
