import * as React from "react";
import { cn } from "@/lib/utils";

export function Alert({
  className,
  variant = "info",
  ...props
}: React.HTMLAttributes<HTMLDivElement> & {
  variant?: "info" | "warning" | "success" | "danger";
}) {
  const styles = {
    info: "border-indigo-200 bg-indigo-50/80 text-indigo-900 dark:border-indigo-800/70 dark:bg-indigo-950/40 dark:text-indigo-200",
    warning:
      "border-amber-200 bg-amber-50/80 text-amber-900 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-200",
    success:
      "border-emerald-200 bg-emerald-50/80 text-emerald-900 dark:border-emerald-800/70 dark:bg-emerald-950/40 dark:text-emerald-200",
    danger:
      "border-rose-200 bg-rose-50/80 text-rose-900 dark:border-rose-800/70 dark:bg-rose-950/40 dark:text-rose-200",
  };
  return (
    <div
      role="alert"
      className={cn("rounded-xl border px-4 py-3 text-sm", styles[variant], className)}
      {...props}
    />
  );
}
