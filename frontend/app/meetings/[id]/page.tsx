"use client";

import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

import { MeetingDetailView } from "@/components/meetings/MeetingDetailView";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Waveform } from "@/components/ui/Waveform";
import { useToast } from "@/context/ToastContext";
import { useMeetingDetail } from "@/hooks/useMeetingDetail";
import { ApiError } from "@/lib/api-client";
import { meetingService } from "@/services/meeting.service";

export default function MeetingDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { showToast } = useToast();
  const { meeting, isLoading, error } = useMeetingDetail(params.id);
  const [isDeleting, setIsDeleting] = useState(false);

  async function handleDelete() {
    if (!meeting) return;
    if (!window.confirm("Delete this meeting? This can't be undone.")) return;

    setIsDeleting(true);
    try {
      await meetingService.remove(meeting.id);
      showToast("Meeting deleted successfully", "success");
      router.push("/meetings");
    } catch (err) {
      const message = err instanceof ApiError ? err.message : "Couldn't delete this meeting.";
      showToast(message, "error");
    } finally {
      setIsDeleting(false);
    }
  }

  if (isLoading) {
    return (
      <div className="flex justify-center py-16">
        <Waveform label="Loading meeting..." />
      </div>
    );
  }

  if (error || !meeting) {
    return <p className="py-8 text-center text-sm text-rose-500">{error ?? "Meeting not found."}</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">{meeting.title}</h1>
          <div className="mt-2 flex items-center gap-3">
            <StatusBadge status={meeting.status} />
            <span className="font-mono text-xs text-[var(--color-muted)]">{meeting.original_filename}</span>
          </div>
        </div>
        <Button variant="danger" onClick={handleDelete} isLoading={isDeleting}>
          Delete
        </Button>
      </div>

      <MeetingDetailView meeting={meeting} />
    </div>
  );
}
