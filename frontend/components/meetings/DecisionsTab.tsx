import { Card } from "@/components/ui/Card";
import type { Decision } from "@/types/api";

function formatTimestamp(seconds: number): string {
  const minutes = Math.floor(seconds / 60);
  const remaining = Math.floor(seconds % 60);
  return `${minutes.toString().padStart(2, "0")}:${remaining.toString().padStart(2, "0")}`;
}

export function DecisionsTab({ decisions }: { decisions: Decision[] }) {
  if (decisions.length === 0) {
    return <p className="text-sm text-[var(--color-muted)]">No decisions were identified in this meeting.</p>;
  }

  return (
    <div className="flex flex-col gap-3">
      {decisions.map((item) => (
        <Card key={item.id} className="border-l-4 border-l-indigo-500">
          <div className="flex items-start justify-between gap-3">
            <p className="font-medium text-[var(--color-text)]">{item.decision}</p>
            {item.timestamp_seconds !== null ? (
              <span className="flex-shrink-0 font-mono text-xs text-[var(--color-muted)]">
                {formatTimestamp(item.timestamp_seconds)}
              </span>
            ) : null}
          </div>
          {item.context ? <p className="mt-2 text-sm text-[var(--color-muted)]">{item.context}</p> : null}
        </Card>
      ))}
    </div>
  );
}
