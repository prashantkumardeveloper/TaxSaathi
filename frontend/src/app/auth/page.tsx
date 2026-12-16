"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { LogIn, Sparkles, UserPlus } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Select } from "@/components/ui/input";
import { useTaxSession } from "@/components/layout/TaxSessionProvider";
import { api, clearStoredAuth, getStoredUser, setStoredAuth } from "@/lib/api";

export default function AuthPage() {
  const router = useRouter();
  const { setIsDemoMode } = useTaxSession();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [cityTier, setCityTier] = useState("metro");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const currentUser = getStoredUser();

  const handleDemoLogin = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.demoLogin();
      setStoredAuth(res.access_token, res.user);
      setIsDemoMode(true);
      setSuccess("Signed into Synthetic Demo Account (Aarav Sharma). Redirecting...");
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Demo login failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      if (mode === "login") {
        const res = await api.login(email, password);
        setStoredAuth(res.access_token, res.user);
        setIsDemoMode(res.user.is_demo);
      } else {
        const res = await api.register({
          email,
          full_name: fullName,
          password,
          city_tier: cityTier,
          age_category: "below_60",
        });
        setStoredAuth(res.access_token, res.user);
        setIsDemoMode(false);
      }
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    clearStoredAuth();
    setIsDemoMode(true);
    setSuccess("Signed out. Switched back to Demo Preview Mode.");
  };

  return (
    <AppShell
      title="Authentication & Demo Login"
      subtitle="Sign in with your account or launch the instant synthetic demo workspace"
    >
      <div className="mx-auto max-w-xl space-y-6">
        {currentUser && (
          <Alert variant="success" className="flex items-center justify-between gap-4">
            <span>
              Currently signed in as <strong>{currentUser.full_name}</strong> ({currentUser.email})
            </span>
            <Button size="sm" variant="outline" onClick={handleLogout}>
              Sign Out
            </Button>
          </Alert>
        )}

        <Card className="border-indigo-200 dark:border-indigo-900">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-indigo-600" />
              Instant Synthetic Demo Access
            </CardTitle>
            <CardDescription>
              Explore Form 16 extraction, FY 2026-27 regime comparisons, TDS projections, and AIS mismatches with realistic synthetic data.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button onClick={handleDemoLogin} disabled={loading} className="w-full">
              <Sparkles className="h-4 w-4" />
              {loading ? "Launching..." : "Continue as Synthetic Demo User (Aarav Sharma)"}
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>{mode === "login" ? "Sign In" : "Create Account"}</CardTitle>
                <CardDescription>
                  {mode === "login"
                    ? "Access your uploaded tax documents and saved scenarios"
                    : "Store your personal FY 2026-27 calculations securely"}
                </CardDescription>
              </div>
              <div className="flex rounded-lg border border-slate-200 p-0.5 dark:border-slate-700">
                <button
                  type="button"
                  onClick={() => setMode("login")}
                  className={`px-3 py-1 text-xs font-medium rounded-md cursor-pointer ${
                    mode === "login" ? "bg-indigo-600 text-white" : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  Login
                </button>
                <button
                  type="button"
                  onClick={() => setMode("register")}
                  className={`px-3 py-1 text-xs font-medium rounded-md cursor-pointer ${
                    mode === "register" ? "bg-indigo-600 text-white" : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  Register
                </button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {error && <Alert variant="danger">{error}</Alert>}
              {success && <Alert variant="success">{success}</Alert>}

              {mode === "register" && (
                <>
                  <div>
                    <Label htmlFor="fullName">Full Name</Label>
                    <Input
                      id="fullName"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="e.g., Priya Verma"
                    />
                  </div>
                  <div>
                    <Label htmlFor="cityTier">City Tier (for HRA Exemption)</Label>
                    <Select
                      id="cityTier"
                      value={cityTier}
                      onChange={(e) => setCityTier(e.target.value)}
                    >
                      <option value="metro">Metro (Delhi, Mumbai, Kolkata, Chennai)</option>
                      <option value="non_metro">Non-Metro</option>
                    </Select>
                  </div>
                </>
              )}

              <div>
                <Label htmlFor="email">Email Address</Label>
                <Input
                  id="email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                />
              </div>

              <div>
                <Label htmlFor="password">Password</Label>
                <Input
                  id="password"
                  type="password"
                  required
                  minLength={6}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Minimum 6 characters"
                />
              </div>

              <Button type="submit" disabled={loading} variant="outline" className="w-full">
                {mode === "login" ? <LogIn className="h-4 w-4" /> : <UserPlus className="h-4 w-4" />}
                {mode === "login" ? "Sign In" : "Create Free Account"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
