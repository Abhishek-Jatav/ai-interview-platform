"use client";

import { useEffect, useState, type ReactNode } from "react";

export function BackendWakeUp({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [checking, setChecking] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [message, setMessage] = useState("");

  // don't ask again after refresh, if already woken in this tab
  useEffect(() => {
    if (sessionStorage.getItem("backendAwake") === "yes") setReady(true);
  }, []);

  // 30 second countdown
  useEffect(() => {
    if (seconds <= 0) return;
    const timer = setTimeout(() => setSeconds(seconds - 1), 1000);
    return () => clearTimeout(timer);
  }, [seconds]);

  async function wakeUp() {
    setChecking(true);
    setMessage("");
    try {
      const res = await fetch("/api/health", { cache: "no-store" });
      if (res.ok) {
        sessionStorage.setItem("backendAwake", "yes");
        setReady(true);
        return;
      }
    } catch {
      // server not reachable yet
    }
    setChecking(false);
    setSeconds(30);
    setMessage("Server is still waking up. Please try again after the timer.");
  }

  if (ready) return <>{children}</>;

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 p-6 text-center">
      <h1 className="text-2xl font-semibold">Wake up the server</h1>
      <p>The free server sleeps when not in use.</p>
      <button
        type="button"
        onClick={wakeUp}
        disabled={checking || seconds > 0}
        className="rounded-lg bg-blue-600 px-6 py-3 text-white disabled:cursor-not-allowed disabled:opacity-50">
        {checking
          ? "Checking..."
          : seconds > 0
            ? `Retry in ${seconds}s`
            : "Wake up backend"}
      </button>
      {message && <p>{message}</p>}
    </main>
  );
}
