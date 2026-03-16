export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";
export const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE || "ws://localhost:8000";

export type Tokens = {
  access_token: string;
  refresh_token: string;
};

const TOKEN_KEY = "rppg_tokens";

export function saveTokens(tokens: Tokens) {
  localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens));
}

export function getTokens(): Tokens | null {
  const raw = localStorage.getItem(TOKEN_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as Tokens;
  } catch {
    return null;
  }
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY);
}

export async function authedFetch(path: string, init: RequestInit = {}) {
  const tokens = getTokens();
  const headers = new Headers(init.headers || {});
  headers.set("Content-Type", "application/json");
  if (tokens?.access_token) {
    headers.set("Authorization", `Bearer ${tokens.access_token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (response.status === 401 && tokens?.refresh_token) {
    const refreshed = await fetch(`${API_BASE}/api/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: tokens.refresh_token }),
    });

    if (refreshed.ok) {
      const newTokens = (await refreshed.json()) as Tokens;
      saveTokens(newTokens);
      return authedFetch(path, init);
    }

    clearTokens();
  }

  return response;
}
