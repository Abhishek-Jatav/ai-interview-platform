import Link from "next/link";

import { Card } from "@/components/ui/Card";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { Meeting } from "@/types/api";

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

function formatDuration(seconds: number | null): string {
  if (!seconds) return "--";
  const minutes = Math.floor(seconds / 60);
  const remaining = seconds % 60;
  return `${minutes}m ${remaining.toString().padStart(2, "0")}s`;
}

export function MeetingCard({ meeting }: { meeting: Meeting }) {
  return (
    <Link href={`/meetings/${meeting.id}`}>
      <Card className="transition-colors hover:border-amber-500/50">
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0">
            <h3 className="truncate font-display text-base font-semibold text-[var(--color-text)]">{meeting.title}</h3>
            <p className="mt-1 font-mono text-xs text-[var(--color-muted)]">
              {formatDate(meeting.created_at)} &middot; {formatDuration(meeting.duration_seconds)} &middot;{" "}
              {meeting.file_type}
            </p>
          </div>
          <StatusBadge status={meeting.status} />
        </div>
        {meeting.status === "FAILED" && meeting.failure_reason ? (
          <p className="mt-3 text-sm text-rose-500">{meeting.failure_reason}</p>
        ) : null}
      </Card>
    </Link>
  );
}
