"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { authedFetch, getTokens } from "@/lib/api";

export default function HomePage() {
  const router = useRouter();

  useEffect(() => {
    const run = async () => {
      const tokens = getTokens();
      if (!tokens) {
        router.replace("/login");
        return;
      }

      const profileRes = await authedFetch("/api/profile");
      if (!profileRes.ok) {
        router.replace("/login");
        return;
      }

      const profile = await profileRes.json();
      if (!profile) {
        router.replace("/profile-setup");
        return;
      }
      router.replace("/dashboard");
    };
    void run();
  }, [router]);

  return (
    <main>
      <section className="loading-shell">
        <h1 className="display-title">Preparing your wellness workspace</h1>
        <p>Checking authentication and profile status before opening your dashboard.</p>
        <div className="loading-line" aria-hidden>
          <span />
        </div>
      </section>
    </main>
  );
}
