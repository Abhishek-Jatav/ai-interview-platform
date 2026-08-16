"use client";

import { StatsSummary } from "@/components/dashboard/StatsSummary";
import { Card } from "@/components/ui/Card";
import { Waveform } from "@/components/ui/Waveform";
import { useAnalytics } from "@/hooks/useAnalytics";

function formatTotalDuration(totalSeconds: number): string {
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  return `${hours}h ${minutes}m`;
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString(undefined, { month: "long", day: "numeric", year: "numeric" });
}

export default function AnalyticsPage() {
  const { analytics, isLoading, error } = useAnalytics();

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
      ) : error || !analytics ? (
        <p className="text-sm text-rose-500">{error ?? "Couldn't load analytics."}</p>
      ) : (
        <>
          <StatsSummary analytics={analytics} />

          <div className="grid gap-4 sm:grid-cols-3">
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">
                {formatTotalDuration(analytics.total_duration_seconds)}
              </p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Total meeting time</p>
            </Card>
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">{analytics.search_count}</p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Searches performed</p>
            </Card>
            <Card className="text-center">
              <p className="font-display text-2xl font-semibold text-[var(--color-text)]">
                {analytics.most_recent_meeting_at ? formatDate(analytics.most_recent_meeting_at) : "—"}
              </p>
              <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">Most recent meeting</p>
            </Card>
          </div>

          <p className="text-center text-xs text-[var(--color-muted)]">
            Member since {formatDate(analytics.member_since)}
          </p>
        </>
      )}
    </div>
  );
}
