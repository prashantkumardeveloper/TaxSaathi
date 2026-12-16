"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Upload,
  FileCheck2,
  Calculator,
  Scale,
  Home,
  SlidersHorizontal,
  TrendingUp,
  GitCompareArrows,
  CalendarClock,
  FileText,
  Settings,
  ShieldAlert,
  HelpCircle,
  LogIn,
  Menu,
  X,
  Sun,
  Moon,
  Sparkles,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { Footer } from "@/components/layout/Footer";
import { Badge } from "@/components/ui/badge";
import { DEVELOPER_CONFIG } from "@/config/developer";

export const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/upload", label: "Document Upload", icon: Upload },
  { href: "/review", label: "Extracted Review", icon: FileCheck2 },
  { href: "/calculator", label: "Tax Calculator", icon: Calculator },
  { href: "/compare", label: "Old vs New Regime", icon: Scale },
  { href: "/hra", label: "HRA Calculator", icon: Home },
  { href: "/simulator", label: "What-if Simulator", icon: SlidersHorizontal },
  { href: "/tds", label: "TDS Projection", icon: TrendingUp },
  { href: "/ais", label: "AIS Reconciliation", icon: GitCompareArrows },
  { href: "/deadlines", label: "Deadline Planner", icon: CalendarClock },
  { href: "/reports", label: "Tax Reports", icon: FileText },
  { href: "/settings", label: "Profile & Settings", icon: Settings },
  { href: "/privacy", label: "Privacy & Data", icon: ShieldAlert },
  { href: "/about", label: "About & Support", icon: HelpCircle },
];

export function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const { theme, toggleTheme, isDemoMode } = useTaxSession();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <div className="flex flex-1">
        {/* Desktop Sidebar */}
        <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 border-r border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
          <div className="flex h-16 items-center justify-between px-5 border-b border-slate-200 dark:border-slate-800">
            <Link href="/" className="flex items-center gap-2.5 font-semibold tracking-tight">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-xs font-bold text-white shadow-xs">
                TS
              </span>
              <div>
                <div className="text-sm font-bold leading-none">{DEVELOPER_CONFIG.projectName}</div>
                <div className="text-[10px] text-slate-500 dark:text-slate-400">FY 2026-27 Planner</div>
              </div>
            </Link>
          </div>

          <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                    active
                      ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/70 dark:hover:text-slate-100"
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </nav>

          <div className="border-t border-slate-200 p-3 dark:border-slate-800">
            <Link
              href="/auth"
              className="flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              <LogIn className="h-3.5 w-3.5" />
              Account / Demo Login
            </Link>
          </div>
        </aside>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="fixed inset-0 z-50 lg:hidden">
            <div
              className="fixed inset-0 bg-slate-950/50 backdrop-blur-xs"
              onClick={() => setMobileOpen(false)}
            />
            <div className="fixed inset-y-0 left-0 w-72 bg-white p-4 shadow-xl dark:bg-slate-900 overflow-y-auto">
              <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-slate-800">
                <Link href="/" className="font-bold text-base" onClick={() => setMobileOpen(false)}>
                  TaxSaathi
                </Link>
                <button
                  type="button"
                  aria-label="Close navigation"
                  onClick={() => setMobileOpen(false)}
                  className="p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
              <nav className="mt-4 space-y-1">
                {NAV_ITEMS.map((item) => {
                  const Icon = item.icon;
                  const active = pathname === item.href;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setMobileOpen(false)}
                      className={cn(
                        "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium",
                        active
                          ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300"
                          : "text-slate-600 dark:text-slate-300"
                      )}
                    >
                      <Icon className="h-4 w-4" />
                      {item.label}
                    </Link>
                  );
                })}
                <Link
                  href="/auth"
                  onClick={() => setMobileOpen(false)}
                  className="mt-3 flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium dark:border-slate-700"
                >
                  <LogIn className="h-4 w-4" />
                  Auth / Demo Login
                </Link>
              </nav>
            </div>
          </div>
        )}

        {/* Main Content */}
        <div className="flex-1 flex flex-col lg:pl-64 min-w-0">
          <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200/90 bg-white/85 px-4 backdrop-blur-md sm:px-6 dark:border-slate-800 dark:bg-slate-900/85">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                aria-label="Open navigation"
                onClick={() => setMobileOpen(true)}
                className="lg:hidden rounded-lg p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div className="min-w-0">
                <h1 className="truncate text-base sm:text-lg font-semibold text-slate-900 dark:text-white">
                  {title}
                </h1>
                {subtitle && (
                  <p className="hidden sm:block truncate text-xs text-slate-500 dark:text-slate-400">
                    {subtitle}
                  </p>
                )}
              </div>
            </div>

            <div className="flex items-center gap-2.5">
              {isDemoMode && (
                <Badge variant="warning" className="hidden sm:inline-flex">
                  <Sparkles className="h-3 w-3" />
                  Synthetic Demo Data
                </Badge>
              )}
              <button
                type="button"
                aria-label="Toggle theme"
                onClick={toggleTheme}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 cursor-pointer"
              >
                {theme === "light" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
              </button>
            </div>
          </header>

          <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto space-y-6">
            {children}
          </main>

          <Footer />
        </div>
      </div>
    </div>
  );
}
