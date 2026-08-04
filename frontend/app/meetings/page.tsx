"use client";

import Link from "next/link";

import { MeetingList } from "@/components/meetings/MeetingList";
import { Button } from "@/components/ui/Button";
import { useMeetings } from "@/hooks/useMeetings";

export default function MeetingsPage() {
  const { meetings, isLoading, error } = useMeetings();

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">Meetings</h1>
          <p className="mt-1 text-sm text-[var(--color-muted)]">All your uploaded meeting recordings.</p>
        </div>
        <Link href="/meetings/upload">
          <Button>Upload meeting</Button>
        </Link>
      </div>

      <MeetingList meetings={meetings} isLoading={isLoading} error={error} />
    </div>
  );
}
