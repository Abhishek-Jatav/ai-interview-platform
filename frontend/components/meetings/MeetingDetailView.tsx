"use client";

import { useState } from "react";

import { ActionItemsTab } from "@/components/meetings/ActionItemsTab";
import { DecisionsTab } from "@/components/meetings/DecisionsTab";
import { SummaryTab } from "@/components/meetings/SummaryTab";
import { TranscriptTab } from "@/components/meetings/TranscriptTab";
import { Card } from "@/components/ui/Card";
import { Waveform } from "@/components/ui/Waveform";
import { cn } from "@/utils/cn";
import type { MeetingDetail } from "@/types/api";

type TabKey = "summary" | "transcript" | "action_items" | "decisions";

const TABS: { key: TabKey; label: string }[] = [
  { key: "summary", label: "Summary" },
  { key: "transcript", label: "Transcript" },
  { key: "action_items", label: "Action Items" },
  { key: "decisions", label: "Decisions" },
];

export function MeetingDetailView({ meeting }: { meeting: MeetingDetail }) {
  const [activeTab, setActiveTab] = useState<TabKey>("summary");

  if (meeting.status === "UPLOADED" || meeting.status === "PROCESSING") {
    return (
      <Card className="flex flex-col items-center gap-3 py-16 text-center">
        <Waveform state="active" />
        <p className="font-medium text-[var(--color-text)]">
          {meeting.status === "UPLOADED"
            ? "Queued for processing..."
            : "Transcribing and analyzing your meeting..."}
        </p>
        <p className="text-sm text-[var(--color-muted)]">
          This page will update automatically when it&apos;s ready.
        </p>
        {meeting.status === "UPLOADED" ? (
          <p className="text-sm text-[var(--color-muted)]">
            Stuck here for over a minute? The background worker is probably not
            running.
          </p>
        ) : null}
      </Card>
    );
  }

  if (meeting.status === "FAILED") {
    return (
      <Card className="border-rose-500/40">
        <p className="font-medium text-rose-500">Processing failed</p>
        <p className="mt-1 text-sm text-[var(--color-muted)]">
          {meeting.failure_reason ??
            "Something went wrong while processing this meeting."}
        </p>
      </Card>
    );
  }

  if (!meeting.transcript) {
    return (
      <p className="text-sm text-[var(--color-muted)]">
        No transcript is available for this meeting.
      </p>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div
        role="tablist"
        aria-label="Meeting detail sections"
        className="flex gap-1 border-b border-[var(--color-border)]">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            role="tab"
            aria-selected={activeTab === tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={cn(
              "relative px-4 py-2.5 font-mono text-xs uppercase tracking-wide transition-colors",
              activeTab === tab.key
                ? "text-amber-500"
                : "text-[var(--color-muted)] hover:text-[var(--color-text)]",
            )}>
            {tab.label}
            {activeTab === tab.key ? (
              <span className="absolute inset-x-2 -bottom-px h-0.5 rounded-full bg-amber-500" />
            ) : null}
          </button>
        ))}
      </div>

      <div>
        {activeTab === "summary" ? (
          <SummaryTab transcript={meeting.transcript} />
        ) : null}
        {activeTab === "transcript" ? (
          <TranscriptTab transcript={meeting.transcript} />
        ) : null}
        {activeTab === "action_items" ? (
          <ActionItemsTab actionItems={meeting.action_items} />
        ) : null}
        {activeTab === "decisions" ? (
          <DecisionsTab decisions={meeting.decisions} />
        ) : null}
      </div>
    </div>
  );
}
