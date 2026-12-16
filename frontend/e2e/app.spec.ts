import { test, expect } from "@playwright/test";
import path from "path";

const SCREENSHOT_DIR = path.resolve(__dirname, "../../docs/screenshots");

const ALL_ROUTES = [
  "/",
  "/auth",
  "/dashboard",
  "/upload",
  "/review",
  "/calculator",
  "/compare",
  "/hra",
  "/simulator",
  "/tds",
  "/ais",
  "/deadlines",
  "/reports",
  "/settings",
  "/privacy",
  "/about",
];

test.describe("TaxSaathi Full-Stack E2E Verification", () => {
  test("visits all 16 routes without uncaught errors and verifies developer branding", async ({ page }) => {
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    for (const route of ALL_ROUTES) {
      await page.goto(route, { waitUntil: "networkidle" });
      await expect(page.locator("body")).toBeVisible();
      // Ensure footer branding is present across pages
      await expect(page.locator("footer")).toContainText("Prashant Kumar");
    }

    // Verify Landing Page Developer / Created By & Contact links
    await page.goto("/", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("Smart Tax Planning for Every Salaried Indian.");
    await expect(page.locator('a[href="mailto:developer.prashant.kumar@gmail.com"]').first()).toBeVisible();
    await expect(page.locator('a[href="tel:+918102985206"]').first()).toBeVisible();
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "landing.png"), fullPage: false });

    expect(pageErrors).toEqual([]);
  });

  test("verifies interactive Dashboard, Compare, HRA, Simulator, AIS and captures screenshots", async ({ page }) => {
    // Dashboard
    await page.goto("/dashboard", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("Synthetic Demo Mode");
    await expect(page.locator("body")).toContainText("₹18,99,000");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "dashboard.png"), fullPage: false });

    // Regime comparison
    await page.goto("/compare", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("New Tax Regime");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "compare.png"), fullPage: false });

    // HRA calculator
    await page.goto("/hra", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("₹2,70,000");

    // What-if simulator
    await page.goto("/simulator", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("Additional Tax Saved");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "simulator.png"), fullPage: false });

    // AIS reconciliation
    await page.goto("/ais", { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("HDFC Bank Ltd.");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "ais.png"), fullPage: false });
  });

  test("checks mobile responsive layout", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/dashboard", { waitUntil: "networkidle" });
    await expect(page.getByRole("button", { name: "Open navigation" })).toBeVisible();
    await page.getByRole("button", { name: "Open navigation" }).click();
    await expect(page.getByRole("navigation").getByRole("link", { name: "HRA Calculator" })).toBeVisible();
  });
});
