import { Card } from "@/components/ui/Card";
import type { Analytics } from "@/types/api";

export function StatsSummary({ analytics }: { analytics: Analytics }) {
  const stats = [
    { label: "Total meetings", value: analytics.total_meetings, accent: "text-[var(--color-text)]" },
    { label: "Completed", value: analytics.completed_meetings, accent: "text-teal-500" },
    {
      label: "Processing",
      value: analytics.uploaded_meetings + analytics.processing_meetings,
      accent: "text-amber-500",
    },
    { label: "Failed", value: analytics.failed_meetings, accent: "text-rose-500" },
  ];

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
      {stats.map((stat) => (
        <Card key={stat.label} className="text-center">
          <p className={`font-display text-3xl font-semibold ${stat.accent}`}>{stat.value}</p>
          <p className="mt-1 text-xs uppercase tracking-wide text-[var(--color-muted)]">{stat.label}</p>
        </Card>
      ))}
    </div>
  );
}
