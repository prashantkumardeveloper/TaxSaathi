import type { Metadata } from "next";
import "./globals.css";
import { TaxSessionProvider } from "@/components/layout/TaxSessionProvider";
import { DEVELOPER_CONFIG } from "@/config/developer";

export const metadata: Metadata = {
  title: `${DEVELOPER_CONFIG.projectName} — ${DEVELOPER_CONFIG.tagline}`,
  description:
    "Deterministic Indian FY 2026-27 tax planning platform with Form 16 & payslip extraction, Old vs New Regime comparison, HRA, TDS projection, and AIS reconciliation.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="antialiased font-sans">
        <TaxSessionProvider>{children}</TaxSessionProvider>
      </body>
    </html>
  );
}
