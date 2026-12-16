import Link from "next/link";
import { Mail, Phone, ShieldCheck, Code2 } from "lucide-react";
import { DEVELOPER_CONFIG } from "@/config/developer";

export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white/90 py-10 text-sm text-slate-600 dark:border-slate-800 dark:bg-slate-950/90 dark:text-slate-400">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 sm:px-6 md:grid-cols-4">
        <div className="space-y-3">
          <div className="flex items-center gap-2 font-semibold text-slate-900 dark:text-white">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-600 text-xs font-bold text-white">
              TS
            </span>
            <span>{DEVELOPER_CONFIG.projectName}</span>
          </div>
          <p className="text-xs leading-relaxed">
            {DEVELOPER_CONFIG.tagline} Deterministic FY 2026-27 tax engine with AI-assisted document extraction.
          </p>
        </div>

        <div>
          <h4 className="mb-3 font-semibold text-slate-900 dark:text-slate-100">Tax Tools</h4>
          <ul className="space-y-2 text-xs">
            <li><Link href="/dashboard" className="hover:text-indigo-600 dark:hover:text-indigo-400">Dashboard</Link></li>
            <li><Link href="/calculator" className="hover:text-indigo-600 dark:hover:text-indigo-400">Tax Calculator</Link></li>
            <li><Link href="/compare" className="hover:text-indigo-600 dark:hover:text-indigo-400">Old vs New Regime</Link></li>
            <li><Link href="/hra" className="hover:text-indigo-600 dark:hover:text-indigo-400">HRA Calculator</Link></li>
            <li><Link href="/simulator" className="hover:text-indigo-600 dark:hover:text-indigo-400">What-if Simulator</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="mb-3 font-semibold text-slate-900 dark:text-slate-100">Compliance & Privacy</h4>
          <ul className="space-y-2 text-xs">
            <li><Link href="/upload" className="hover:text-indigo-600 dark:hover:text-indigo-400">Upload Form 16 / Payslip</Link></li>
            <li><Link href="/ais" className="hover:text-indigo-600 dark:hover:text-indigo-400">AIS Reconciliation</Link></li>
            <li><Link href="/deadlines" className="hover:text-indigo-600 dark:hover:text-indigo-400">Tax Deadline Planner</Link></li>
            <li><Link href="/privacy" className="hover:text-indigo-600 dark:hover:text-indigo-400">Privacy & Data Deletion</Link></li>
            <li><Link href="/about" className="hover:text-indigo-600 dark:hover:text-indigo-400">About & Help Support</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="mb-3 font-semibold text-slate-900 dark:text-slate-100">Developer & Support</h4>
          <div className="space-y-2 text-xs">
            <p className="flex items-center gap-1.5 font-medium text-slate-800 dark:text-slate-200">
              <Code2 className="h-3.5 w-3.5 text-indigo-500" />
              Built by {DEVELOPER_CONFIG.developerName}
            </p>
            <p>
              <a
                href={DEVELOPER_CONFIG.emailHref}
                className="inline-flex items-center gap-1.5 text-indigo-600 hover:underline dark:text-indigo-400"
              >
                <Mail className="h-3.5 w-3.5" />
                {DEVELOPER_CONFIG.email}
              </a>
            </p>
            <p>
              <a
                href={DEVELOPER_CONFIG.mobileHref}
                className="inline-flex items-center gap-1.5 text-indigo-600 hover:underline dark:text-indigo-400"
              >
                <Phone className="h-3.5 w-3.5" />
                {DEVELOPER_CONFIG.mobile}
              </a>
            </p>
            <p className="flex items-center gap-1.5 text-slate-500">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-500" />
              Planning estimates only — not formal CA advice.
            </p>
          </div>
        </div>
      </div>

      <div className="mx-auto mt-8 flex max-w-7xl flex-col items-center justify-between gap-2 border-t border-slate-200/80 px-4 pt-6 text-xs text-slate-500 sm:flex-row sm:px-6 dark:border-slate-800">
        <span>© {new Date().getFullYear()} {DEVELOPER_CONFIG.projectName}. Created by {DEVELOPER_CONFIG.developerName}.</span>
        <span>FY 2026-27 (AY 2027-28) Rules • Zero-Key Demo Mode Ready</span>
      </div>
    </footer>
  );
}
