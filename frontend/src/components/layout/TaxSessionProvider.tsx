"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { DEFAULT_DEMO_INPUT, type TaxInputPayload } from "@/lib/tax-types";

interface TaxSessionContextValue {
  theme: "light" | "dark";
  toggleTheme: () => void;
  taxInput: TaxInputPayload;
  setTaxInput: React.Dispatch<React.SetStateAction<TaxInputPayload>>;
  isDemoMode: boolean;
  setIsDemoMode: (val: boolean) => void;
}

const TaxSessionContext = createContext<TaxSessionContextValue | null>(null);

export function TaxSessionProvider({ children }: { children: React.ReactNode }) {
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [taxInput, setTaxInput] = useState<TaxInputPayload>(DEFAULT_DEMO_INPUT);
  const [isDemoMode, setIsDemoMode] = useState<boolean>(true);

  useEffect(() => {
    const saved = window.localStorage.getItem("taxsaathi_theme");
    if (saved === "dark" || saved === "light") {
      setTheme(saved);
      document.documentElement.classList.toggle("dark", saved === "dark");
    }
  }, []);

  const toggleTheme = () => {
    setTheme((prev) => {
      const next = prev === "light" ? "dark" : "light";
      window.localStorage.setItem("taxsaathi_theme", next);
      document.documentElement.classList.toggle("dark", next === "dark");
      return next;
    });
  };

  return (
    <TaxSessionContext.Provider
      value={{ theme, toggleTheme, taxInput, setTaxInput, isDemoMode, setIsDemoMode }}
    >
      {children}
    </TaxSessionContext.Provider>
  );
}

export function useTaxSession() {
  const ctx = useContext(TaxSessionContext);
  if (!ctx) {
    throw new Error("useTaxSession must be used inside TaxSessionProvider");
  }
  return ctx;
}
