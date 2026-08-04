import { Card } from "@/components/ui/Card";
import type { ActionItem } from "@/types/api";

export function ActionItemsTab({ actionItems }: { actionItems: ActionItem[] }) {
  if (actionItems.length === 0) {
    return <p className="text-sm text-[var(--color-muted)]">No action items were found in this meeting.</p>;
  }

  return (
    <div className="flex flex-col gap-3">
      {actionItems.map((item) => (
        <Card key={item.id} className="border-l-4 border-l-teal-500">
          <p className="font-medium text-[var(--color-text)]">{item.task}</p>
          <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-[var(--color-muted)]">
            <span>
              Assignee: <span className="font-medium text-[var(--color-text)]">{item.assignee ?? "Not specified"}</span>
            </span>
            <span>
              Deadline: <span className="font-medium text-[var(--color-text)]">{item.deadline ?? "Not specified"}</span>
            </span>
          </div>
          {item.context ? <p className="mt-2 text-sm text-[var(--color-muted)]">{item.context}</p> : null}
        </Card>
      ))}
    </div>
  );
}
