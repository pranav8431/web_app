"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { API_BASE, saveTokens } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    setLoading(false);
    if (!res.ok) {
      setError("Invalid email or password");
      return;
    }

    const data = await res.json();
    saveTokens(data);
    router.push("/");
  };

  return (
    <main>
      <section className="auth-shell">
        <aside className="hero-panel">
          <p className="status-pill">Camera + Signal Intelligence</p>
          <h1 className="display-title">Track your wellness trends in under 20 seconds.</h1>
          <p>
            Use your webcam to estimate heart rate and blood pressure trends with guided posture and
            confidence indicators.
          </p>
          <div className="hero-badges">
            <span>Live Progress</span>
            <span>Session History</span>
            <span>Profile-Aware Results</span>
          </div>
        </aside>

        <div className="card">
          <div className="card-header">
            <h1>Welcome Back</h1>
            <p>Sign in to continue to your wellness dashboard.</p>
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
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </label>
            {error ? <div className="error">{error}</div> : null}
            <button className="btn-primary" disabled={loading}>
              {loading ? "Signing in..." : "Login"}
            </button>
          </form>
          <p className="inline-note">
            No account? <Link href="/signup">Create one</Link>
          </p>
        </div>
      </section>
    </main>
  );
}
