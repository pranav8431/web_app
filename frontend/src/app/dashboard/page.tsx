"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { API_BASE, WS_BASE, authedFetch, clearTokens, getTokens } from "@/lib/api";

type VitalsMessage = {
  hr_bpm: number | null;
  bp_sys: number | null;
  bp_dia: number | null;
  confidence: number;
  quality: number;
  progress: number;
  face_detected: boolean;
};

type Reading = {
  id: number;
  hr_bpm: number | null;
  bp_sys: number | null;
  bp_dia: number | null;
  bmi_snapshot: number | null;
  measured_at: string;
};

export default function DashboardPage() {
  const router = useRouter();
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const timerRef = useRef<number | null>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [status, setStatus] = useState("Idle");
  const [running, setRunning] = useState(false);
  const [vitals, setVitals] = useState<VitalsMessage | null>(null);
  const [history, setHistory] = useState<Reading[]>([]);
  const [error, setError] = useState("");
  const [elapsedMs, setElapsedMs] = useState(0);

  useEffect(() => {
    const init = async () => {
      const tokens = getTokens();
      if (!tokens) {
        router.replace("/login");
        return;
      }

      const profileRes = await authedFetch("/api/profile");
      if (profileRes.status === 401) {
        clearTokens();
        router.replace("/login");
        return;
      }
      const profile = await profileRes.json();
      if (!profile) {
        router.replace("/profile-setup");
        return;
      }

      const historyRes = await authedFetch("/api/vitals/history?limit=10");
      if (historyRes.ok) {
        setHistory((await historyRes.json()) as Reading[]);
      }
    };

    void init();
    return () => stopSession();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [router]);

  const progressPct = useMemo(() => Math.round((vitals?.progress || 0) * 100), [vitals]);

  const stopSession = () => {
    setRunning(false);
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: "stop" }));
      wsRef.current.close();
      wsRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
  };

  const sendFrame = () => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    if (!videoRef.current || !canvasRef.current) return;

    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const jpg = canvas.toDataURL("image/jpeg", 0.75);
    wsRef.current.send(JSON.stringify({ type: "frame", frame: jpg }));
  };

  const startSession = async () => {
    setError("");
    setStatus("Requesting camera permission...");
    setElapsedMs(0);

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }
    } catch {
      setError("Camera permission denied or unavailable.");
      return;
    }

    const tokens = getTokens();
    if (!tokens?.access_token) {
      setError("Not authenticated.");
      return;
    }

    setRunning(true);
    setStatus("Connecting to vitals stream...");

    const ws = new WebSocket(`${WS_BASE}/api/vitals/ws?token=${encodeURIComponent(tokens.access_token)}`);
    wsRef.current = ws;

    ws.onopen = () => {
      setStatus("Measuring. Hold still for 10-20 seconds.");
      ws.send(JSON.stringify({ type: "start", fps: 30 }));
      timerRef.current = window.setInterval(() => {
        sendFrame();
        setElapsedMs((ms) => ms + 150);
      }, 150);
    };

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "metrics") {
        setVitals(msg as VitalsMessage);
        if (!msg.face_detected) {
          setStatus("Face not detected. Center your face and improve lighting.");
        }
      }
      if (msg.type === "final") {
        setStatus("Measurement complete");
        void authedFetch("/api/vitals/history?limit=10").then(async (res) => {
          if (res.ok) setHistory((await res.json()) as Reading[]);
        });
        stopSession();
      }
      if (msg.type === "error") {
        setError(msg.message || "Stream error");
      }
    };

    ws.onerror = () => setError("WebSocket stream error.");
    ws.onclose = () => {
      if (running) {
        setRunning(false);
      }
    };
  };

  const logout = async () => {
    const tokens = getTokens();
    if (tokens?.refresh_token) {
      await fetch(`${API_BASE}/api/auth/logout`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: tokens.refresh_token }),
      });
    }
    clearTokens();
    router.replace("/login");
  };

  return (
    <main>
      <div className="dashboard">
        <header className="dashboard-header">
          <div className="dashboard-title">
            <h1 className="display-title">Wellness Vitals Dashboard</h1>
            <p>Run a camera session in stable lighting for the most reliable confidence score.</p>
          </div>
          <button className="btn-secondary" onClick={logout}>Logout</button>
        </header>

        <div className="warning">
          Wellness estimate only. Do not use these values for diagnosis. Keep your face centered and
          reduce motion.
        </div>

        <section className="dashboard-panels">
          <div className="panel grid">
            <video ref={videoRef} muted playsInline />
            <canvas ref={canvasRef} style={{ display: "none" }} />

            <div className="status-line">
              <span className="status-pill">Status: {status}</span>
              <span className="status-pill">Elapsed: {(elapsedMs / 1000).toFixed(1)}s</span>
              <span className="status-pill">Progress: {progressPct}%</span>
            </div>

            <div className="meter" aria-label="Measurement progress">
              <span style={{ width: `${progressPct}%` }} />
            </div>

            {error ? <div className="error">{error}</div> : null}

            <div className="button-row">
              <button className="btn-primary" onClick={startSession} disabled={running}>
                Check Vitals
              </button>
              <button className="btn-secondary" onClick={stopSession} disabled={!running}>
                Stop
              </button>
            </div>
          </div>

          <div className="panel grid">
            <div className="result">
              <div className="metric">
                <strong>Heart Rate</strong>
                <div className="metric-value">{vitals?.hr_bpm ? `${vitals.hr_bpm.toFixed(0)} bpm` : "--"}</div>
              </div>
              <div className="metric">
                <strong>Blood Pressure</strong>
                <div className="metric-value">
                  {vitals?.bp_sys && vitals?.bp_dia
                    ? `${vitals.bp_sys.toFixed(0)}/${vitals.bp_dia.toFixed(0)} mmHg`
                    : "--"}
                </div>
              </div>
              <div className="metric">
                <strong>Confidence</strong>
                <div className="metric-value">{vitals ? `${Math.round(vitals.confidence * 100)}%` : "--"}</div>
              </div>
              <div className="metric">
                <strong>Signal Quality</strong>
                <div className="metric-value">{vitals ? `${Math.round(vitals.quality * 100)}%` : "--"}</div>
              </div>
            </div>

            <div className="grid">
              <h2>Recent History</h2>
              {history.length === 0 ? <p>No readings yet.</p> : null}
              <div className="history-list">
                {history.map((h) => (
                  <div key={h.id} className="history-item">
                    <strong>{new Date(h.measured_at).toLocaleString()}</strong>
                    <div>HR: {h.hr_bpm ? h.hr_bpm.toFixed(0) : "--"} bpm</div>
                    <div>
                      BP: {h.bp_sys && h.bp_dia ? `${h.bp_sys.toFixed(0)}/${h.bp_dia.toFixed(0)}` : "--"} mmHg
                    </div>
                    <div>BMI snapshot: {h.bmi_snapshot ? h.bmi_snapshot.toFixed(2) : "--"}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}
