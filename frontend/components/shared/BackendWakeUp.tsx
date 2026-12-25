"use client";

import { useEffect, useState, type ReactNode } from "react";

export function BackendWakeUp({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [checking, setChecking] = useState(false);
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    if (seconds <= 0) return;
    const timer = setTimeout(() => setSeconds(seconds - 1), 1000);
    return () => clearTimeout(timer);
  }, [seconds]);

  async function wakeUp() {
    setChecking(true);
    try {
      const res = await fetch("/api/health", { cache: "no-store" });
      if (res.ok) {
        setReady(true);
        return;
      }
      setSeconds(30);
    } catch {
      setSeconds(30);
    } finally {
      setChecking(false);
    }
  }

  if (ready) return <>{children}</>;

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 p-6 text-center">
      <h1 className="text-2xl font-semibold">Wake up the server</h1>
      <p>
        The free server sleeps when not in use. It may take about a minute to
        start.
      </p>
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
    </main>
  );
}
