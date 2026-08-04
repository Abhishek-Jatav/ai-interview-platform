import { Waveform } from "@/components/ui/Waveform";
import { cn } from "@/utils/cn";
import type { MeetingStatus } from "@/types/api";

const STATUS_LABEL: Record<MeetingStatus, string> = {
  UPLOADED: "Uploaded",
  PROCESSING: "Processing",
  COMPLETED: "Completed",
  FAILED: "Failed",
};

export function StatusBadge({ status }: { status: MeetingStatus }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium",
        status === "COMPLETED" && "border-teal-500/40 bg-teal-500/10 text-teal-600 dark:text-teal-400",
        status === "PROCESSING" && "border-amber-500/40 bg-amber-500/10 text-amber-600 dark:text-amber-400",
        status === "UPLOADED" && "border-indigo-500/40 bg-indigo-500/10 text-indigo-600 dark:text-indigo-400",
        status === "FAILED" && "border-rose-500/40 bg-rose-500/10 text-rose-600 dark:text-rose-400"
      )}
    >
      {status === "PROCESSING" ? <Waveform size="sm" state="active" /> : null}
      {STATUS_LABEL[status]}
    </span>
  );
}
