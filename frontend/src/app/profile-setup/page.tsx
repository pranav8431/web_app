"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useMemo, useState } from "react";
import { authedFetch, clearTokens, getTokens } from "@/lib/api";

export default function ProfileSetupPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [age, setAge] = useState("25");
  const [heightCm, setHeightCm] = useState("170");
  const [weightKg, setWeightKg] = useState("70");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const tokens = getTokens();
    if (!tokens) {
      router.replace("/login");
    }
  }, [router]);

  const bmiPreview = useMemo(() => {
    const h = Number(heightCm) / 100;
    const w = Number(weightKg);
    if (!h || !w) return "--";
    return (w / (h * h)).toFixed(2);
  }, [heightCm, weightKg]);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    const res = await authedFetch("/api/profile", {
      method: "PUT",
      body: JSON.stringify({
        name,
        age: Number(age),
        height_cm: Number(heightCm),
        weight_kg: Number(weightKg),
      }),
    });

    setLoading(false);
    if (res.status === 401) {
      clearTokens();
      router.replace("/login");
      return;
    }
    if (!res.ok) {
      setError("Invalid profile fields. Please check values.");
      return;
    }

    router.push("/dashboard");
  };

  return (
    <main>
      <section className="auth-shell">
        <aside className="hero-panel">
          <p className="status-pill">Step 2 of 2</p>
          <h1 className="display-title">Set up your baseline profile.</h1>
          <p>
            Your age, height, and weight are used to personalize snapshots and keep trends comparable
            between sessions.
          </p>
          <div className="hero-badges">
            <span>Personalized Metrics</span>
            <span>BMI Preview</span>
            <span>Editable Anytime</span>
          </div>
        </aside>

        <div className="card">
          <div className="card-header">
            <h1>Profile Setup</h1>
            <p>Complete your profile before using camera vitals.</p>
          </div>
          <div className="warning">Wellness estimate only. This is not a diagnosis tool.</div>
          <form onSubmit={onSubmit}>
            <label>
              Name
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Full name" required />
            </label>
            <div className="split-grid">
              <label>
                Age
                <input type="number" value={age} onChange={(e) => setAge(e.target.value)} placeholder="25" required />
              </label>
              <label>
                Height (cm)
                <input
                  type="number"
                  value={heightCm}
                  onChange={(e) => setHeightCm(e.target.value)}
                  placeholder="170"
                  required
                />
              </label>
            </div>
            <label>
              Weight (kg)
              <input
                type="number"
                value={weightKg}
                onChange={(e) => setWeightKg(e.target.value)}
                placeholder="70"
                required
              />
            </label>
            <p>
              BMI preview: <strong>{bmiPreview}</strong>
            </p>
            {error ? <div className="error">{error}</div> : null}
            <button className="btn-primary" disabled={loading}>
              {loading ? "Saving..." : "Save profile"}
            </button>
          </form>
        </div>
      </section>
    </main>
  );
}
