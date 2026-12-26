"use client";

import Link from "next/link";

import { StatsSummary } from "@/components/dashboard/StatsSummary";
import { MeetingList } from "@/components/meetings/MeetingList";
import { UploadForm } from "@/components/meetings/UploadForm";
import { Card } from "@/components/ui/Card";
import { Waveform } from "@/components/ui/Waveform";
import { useAuth } from "@/context/AuthContext";
import { useAnalytics } from "@/hooks/useAnalytics";
import { useMeetings } from "@/hooks/useMeetings";

export default function DashboardPage() {
  const { user } = useAuth();
  const { meetings, isLoading, error } = useMeetings();
  const { analytics, isLoading: analyticsLoading } = useAnalytics();
  const recentMeetings = meetings.slice(0, 4);

  return (
    <div className="flex flex-col gap-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">
            Welcome back{user ? `, ${user.name.split(" ")[0]}` : ""}
          </h1>
          <p className="mt-1 text-sm text-[var(--color-muted)]">Here&apos;s what&apos;s happening across your meetings.</p>
        </div>
      </div>

      <Card>
        <UploadForm />
      </Card>

      {analyticsLoading || !analytics ? (
        <div className="flex justify-center py-6">
          <Waveform label="Loading stats..." size="sm" />
        </div>
      ) : (
        <StatsSummary analytics={analytics} />
      )}

      <div>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-display text-lg font-semibold text-[var(--color-text)]">Recent meetings</h2>
          <Link href="/meetings" className="text-sm font-medium text-amber-500 hover:text-amber-400">
            View all
          </Link>
        </div>
        <MeetingList meetings={recentMeetings} isLoading={isLoading} error={error} />
      </div>
    </div>
  );
}
