"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { API_BASE, saveTokens } from "@/lib/api";

export default function SignupPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    const signupRes = await fetch(`${API_BASE}/api/auth/signup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    if (!signupRes.ok) {
      setLoading(false);
      setError("Could not create account. Use a different email or stronger password.");
      return;
    }

    const loginRes = await fetch(`${API_BASE}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    setLoading(false);
    if (!loginRes.ok) {
      setError("Signup worked, but login failed. Try logging in manually.");
      router.push("/login");
      return;
    }

    saveTokens(await loginRes.json());
    router.push("/profile-setup");
  };

  return (
    <main>
      <section className="auth-shell">
        <aside className="hero-panel">
          <p className="status-pill">New User Setup</p>
          <h1 className="display-title">Build your personalized baseline before each vitals scan.</h1>
          <p>
            Create your account, complete your profile, then run guided webcam sessions to compare
            trends over time.
          </p>
          <div className="hero-badges">
            <span>Quick Onboarding</span>
            <span>BMI Snapshot</span>
            <span>History Timeline</span>
          </div>
        </aside>

        <div className="card">
          <div className="card-header">
            <h1>Create Account</h1>
            <p>Get started with your profile and camera vitals check.</p>
          </div>
          <form onSubmit={onSubmit}>
            <label>
              Email
              <input
                type="email"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </label>
            <label>
              Password
              <input
                type="password"
                placeholder="At least 8 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={8}
              />
            </label>
            {error ? <div className="error">{error}</div> : null}
            <button className="btn-primary" disabled={loading}>
              {loading ? "Creating..." : "Sign up"}
            </button>
          </form>
          <p className="inline-note">
            Already have an account? <Link href="/login">Login</Link>
          </p>
        </div>
      </section>
    </main>
  );
}
