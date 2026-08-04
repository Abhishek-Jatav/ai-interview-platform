import { MeetingCard } from "@/components/meetings/MeetingCard";
import { Waveform } from "@/components/ui/Waveform";
import type { Meeting } from "@/types/api";

interface MeetingListProps {
  meetings: Meeting[];
  isLoading: boolean;
  error: string | null;
  emptyMessage?: string;
}

export function MeetingList({ meetings, isLoading, error, emptyMessage }: MeetingListProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-16">
        <Waveform label="Loading meetings..." />
      </div>
    );
  }

  if (error) {
    return <p className="py-8 text-center text-sm text-rose-500">{error}</p>;
  }

  if (meetings.length === 0) {
    return (
      <p className="py-8 text-center text-sm text-[var(--color-muted)]">
        {emptyMessage ?? "No meetings yet. Upload your first recording to get started."}
      </p>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {meetings.map((meeting) => (
        <MeetingCard key={meeting.id} meeting={meeting} />
      ))}
    </div>
  );
}
