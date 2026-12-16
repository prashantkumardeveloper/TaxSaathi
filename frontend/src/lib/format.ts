/**
 * Format currency in Indian Numbering System (Lakhs / Crores), e.g., ₹12,75,000.
 */
export function formatINR(amount: number | undefined | null, showDecimals = false): string {
  const num = Number(amount ?? 0);
  if (!Number.isFinite(num)) return "₹0";
  const formatted = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: showDecimals ? 2 : 0,
    maximumFractionDigits: showDecimals ? 2 : 0,
  }).format(num);
  return formatted;
}

export function formatCompactINR(amount: number | undefined | null): string {
  const num = Number(amount ?? 0);
  if (!Number.isFinite(num)) return "₹0";
  const abs = Math.abs(num);
  const sign = num < 0 ? "-" : "";
  if (abs >= 10_000_000) return `${sign}₹${(abs / 10_000_000).toFixed(2)} Cr`;
  if (abs >= 100_000) return `${sign}₹${(abs / 100_000).toFixed(2)} L`;
  if (abs >= 1_000) return `${sign}₹${(abs / 1_000).toFixed(1)}k`;
  return formatINR(num);
}

export function formatPercent(val: number | undefined | null): string {
  const num = Number(val ?? 0);
  return `${num.toFixed(1)}%`;
}
