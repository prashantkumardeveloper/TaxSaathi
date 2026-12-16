import { describe, expect, it } from "vitest";
import { formatCompactINR, formatINR, formatPercent } from "@/lib/format";
import { DEVELOPER_CONFIG } from "@/config/developer";

describe("INR formatting utilities", () => {
  it("formats Indian Rupee amounts using lakh/crore grouping", () => {
    expect(formatINR(1275000)).toBe("₹12,75,000");
    expect(formatINR(0)).toBe("₹0");
    expect(formatCompactINR(1250000)).toBe("₹12.50 L");
    expect(formatCompactINR(25000000)).toBe("₹2.50 Cr");
    expect(formatPercent(12.34)).toBe("12.3%");
  });

  it("exposes centralized developer branding configuration", () => {
    expect(DEVELOPER_CONFIG.developerName).toBe("Prashant Kumar");
    expect(DEVELOPER_CONFIG.email).toBe("developer.prashant.kumar@gmail.com");
    expect(DEVELOPER_CONFIG.mobile).toBe("+91 8102985206");
    expect(DEVELOPER_CONFIG.emailHref).toBe("mailto:developer.prashant.kumar@gmail.com");
    expect(DEVELOPER_CONFIG.mobileHref).toBe("tel:+918102985206");
  });
});
