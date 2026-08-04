"use client";

import { StatsSummary } from "@/components/dashboard/StatsSummary";
import { Card } from "@/components/ui/Card";
import { Waveform } from "@/components/ui/Waveform";
import { useMeetings } from "@/hooks/useMeetings";

function formatTotalDuration(totalSeconds: number): string {
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  return `${hours}h ${minutes}m`;
}

export default function AnalyticsPage() {
  const { meetings, isLoading, error } = useMeetings();

  const totalDuration = meetings.reduce((sum, m) => sum + (m.duration_seconds ?? 0), 0);
  const audioCount = meetings.filter((m) => m.file_type === "AUDIO").length;
  const videoCount = meetings.filter((m) => m.file_type === "VIDEO").length;

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">Analytics</h1>
        <p className="mt-1 text-sm text-[var(--color-muted)]">An overview of your meeting activity.</p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-16">
          <Waveform label="Loading analytics..." />
        </div>
      ) : error ? (
        <p className="text-sm text-rose-500">{error}</p>
      ) : (
        <>
          <StatsSummary meetings={meetings} />

          <div className="grid gap-4 sm:grid-cols-3">
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">
                {formatTotalDuration(totalDuration)}
              </p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Total meeting time</p>
            </Card>
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">{audioCount}</p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Audio recordings</p>
            </Card>
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">{videoCount}</p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Video recordings</p>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
