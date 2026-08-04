import { Card } from "@/components/ui/Card";
import type { Meeting } from "@/types/api";

function countByStatus(meetings: Meeting[], status: Meeting["status"]): number {
  return meetings.filter((m) => m.status === status).length;
}

export function StatsSummary({ meetings }: { meetings: Meeting[] }) {
  const stats = [
    { label: "Total meetings", value: meetings.length, accent: "text-[var(--color-text)]" },
    { label: "Completed", value: countByStatus(meetings, "COMPLETED"), accent: "text-teal-500" },
    { label: "Processing", value: countByStatus(meetings, "PROCESSING"), accent: "text-amber-500" },
    { label: "Failed", value: countByStatus(meetings, "FAILED"), accent: "text-rose-500" },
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
