"use client";

import React, { useEffect, useState } from "react";
import { Save, Settings } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Label, Select } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import type { UserProfile } from "@/lib/tax-types";

export default function SettingsPage() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getProfile()
      .then((res) => setProfile(res.user))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load profile"))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    setSaving(true);
    setMessage(null);
    setError(null);
    try {
      await api.updateProfile({
        full_name: profile.full_name,
        employer_name: profile.employer_name,
        pan_masked: profile.pan_masked,
        age_category: profile.age_category,
        employment_type: profile.employment_type,
        city_tier: profile.city_tier,
        financial_year: profile.financial_year,
        preferred_regime: profile.preferred_regime,
        auto_delete_hours: profile.auto_delete_hours,
      });
      setMessage("Profile and tax preferences updated.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update settings");
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell
      title="User Profile & Settings"
      subtitle="Manage taxpayer profile defaults, city tier, preferred regime, and document retention window"
    >
      {error && <Alert variant="danger">{error}</Alert>}
      {message && <Alert variant="success">{message}</Alert>}

      {loading || !profile ? (
        <Skeleton className="h-80 w-full" />
      ) : (
        <Card className="max-w-3xl">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Settings className="h-5 w-5 text-indigo-600" />
              Taxpayer Preferences
            </CardTitle>
            <CardDescription>{profile.email}</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSave} className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Full Name</Label>
                <Input
                  value={profile.full_name}
                  onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                />
              </div>
              <div>
                <Label>Masked PAN (Display Only)</Label>
                <Input
                  value={profile.pan_masked}
                  onChange={(e) => setProfile({ ...profile, pan_masked: e.target.value })}
                />
              </div>
              <div>
                <Label>Employer Name</Label>
                <Input
                  value={profile.employer_name}
                  onChange={(e) => setProfile({ ...profile, employer_name: e.target.value })}
                />
              </div>
              <div>
                <Label>Financial Year</Label>
                <Select
                  value={profile.financial_year}
                  onChange={(e) => setProfile({ ...profile, financial_year: e.target.value })}
                >
                  <option value="FY 2026-27">FY 2026-27</option>
                  <option value="FY 2025-26">FY 2025-26</option>
                </Select>
              </div>
              <div>
                <Label>City Tier</Label>
                <Select
                  value={profile.city_tier}
                  onChange={(e) =>
                    setProfile({ ...profile, city_tier: e.target.value as "metro" | "non_metro" })
                  }
                >
                  <option value="metro">Metro</option>
                  <option value="non_metro">Non-Metro</option>
                </Select>
              </div>
              <div>
                <Label>Preferred Regime</Label>
                <Select
                  value={profile.preferred_regime}
                  onChange={(e) =>
                    setProfile({ ...profile, preferred_regime: e.target.value as "new" | "old" })
                  }
                >
                  <option value="new">New Regime (Default)</option>
                  <option value="old">Old Regime</option>
                </Select>
              </div>
              <div>
                <Label>Auto-Delete Uploaded Files After (Hours)</Label>
                <Input
                  type="number"
                  min={1}
                  max={720}
                  value={profile.auto_delete_hours}
                  onChange={(e) =>
                    setProfile({ ...profile, auto_delete_hours: Number(e.target.value) || 24 })
                  }
                />
              </div>
              <div className="sm:col-span-2 pt-2">
                <Button type="submit" disabled={saving}>
                  <Save className="h-4 w-4" />
                  {saving ? "Saving..." : "Save Settings"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}
    </AppShell>
  );
}
