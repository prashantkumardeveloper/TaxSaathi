import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Footer } from "@/components/layout/Footer";

describe("Developer branding in Footer", () => {
  it("renders Prashant Kumar contact links", () => {
    render(<Footer />);
    expect(screen.getByText(/Built by Prashant Kumar/i)).toBeInTheDocument();
    const emailLink = screen.getByRole("link", {
      name: /developer\.prashant\.kumar@gmail\.com/i,
    });
    expect(emailLink).toHaveAttribute("href", "mailto:developer.prashant.kumar@gmail.com");
    const phoneLink = screen.getByRole("link", { name: /\+91 8102985206/i });
    expect(phoneLink).toHaveAttribute("href", "tel:+918102985206");
  });
});
