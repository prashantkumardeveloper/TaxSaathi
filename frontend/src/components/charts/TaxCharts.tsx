"use client";

import React from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
  AreaChart,
  Area,
} from "recharts";
import { formatCompactINR, formatINR } from "@/lib/format";
import type { TaxComparisonResult, TDSProjectionResponse } from "@/lib/tax-types";

export function RegimeComparisonChart({
  comparison,
}: {
  comparison: TaxComparisonResult;
}) {
  const data = [
    {
      name: "Taxable Income",
      "New Regime": comparison.new_regime.taxable_income,
      "Old Regime": comparison.old_regime.taxable_income,
    },
    {
      name: "Total Deductions",
      "New Regime": comparison.new_regime.total_deductions,
      "Old Regime": comparison.old_regime.total_deductions,
    },
    {
      name: "Total Tax",
      "New Regime": comparison.new_regime.total_tax_liability,
      "Old Regime": comparison.old_regime.total_tax_liability,
    },
  ];

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" opacity={0.35} />
          <XAxis dataKey="name" tick={{ fontSize: 12 }} />
          <YAxis tickFormatter={(v) => formatCompactINR(Number(v))} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(value) => formatINR(Number(value))} />
          <Legend />
          <Bar dataKey="New Regime" fill="#4f46e5" radius={[6, 6, 0, 0]} />
          <Bar dataKey="Old Regime" fill="#10b981" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function MonthlyTdsChart({
  projection,
}: {
  projection: TDSProjectionResponse;
}) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={projection.schedule}
          margin={{ top: 10, right: 16, left: 0, bottom: 0 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" opacity={0.35} />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} />
          <YAxis tickFormatter={(v) => formatCompactINR(Number(v))} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(value) => formatINR(Number(value))} />
          <Legend />
          <Area
            type="monotone"
            dataKey="cumulative_tds"
            name="Cumulative TDS"
            stroke="#4f46e5"
            fill="#4f46e5"
            fillOpacity={0.18}
          />
          <Area
            type="monotone"
            dataKey="target_cumulative"
            name="Even Target"
            stroke="#10b981"
            fill="#10b981"
            fillOpacity={0.08}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export function WhatIfBarChart({
  baselineNew,
  baselineOld,
  simNew,
  simOld,
}: {
  baselineNew: number;
  baselineOld: number;
  simNew: number;
  simOld: number;
}) {
  const data = [
    { name: "New Regime", Baseline: baselineNew, Simulated: simNew },
    { name: "Old Regime", Baseline: baselineOld, Simulated: simOld },
  ];

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" opacity={0.35} />
          <XAxis dataKey="name" tick={{ fontSize: 12 }} />
          <YAxis tickFormatter={(v) => formatCompactINR(Number(v))} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(v) => formatINR(Number(v))} />
          <Legend />
          <Bar dataKey="Baseline" fill="#94a3b8" radius={[6, 6, 0, 0]} />
          <Bar dataKey="Simulated" fill="#10b981" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
