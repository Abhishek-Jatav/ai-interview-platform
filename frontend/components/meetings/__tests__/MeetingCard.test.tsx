import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { MeetingCard } from "@/components/meetings/MeetingCard";
import type { Meeting } from "@/types/api";

vi.mock("next/link", () => ({
  default: ({ children, href }: { children: React.ReactNode; href: string }) => <a href={href}>{children}</a>,
}));

function makeMeeting(overrides: Partial<Meeting> = {}): Meeting {
  return {
    id: "meeting-1",
    title: "Weekly Standup",
    file_type: "AUDIO",
    original_filename: "standup.mp3",
    duration_seconds: 185,
    status: "COMPLETED",
    failure_reason: null,
    created_at: "2026-01-15T10:00:00Z",
    updated_at: "2026-01-15T10:05:00Z",
    ...overrides,
  };
}

describe("MeetingCard", () => {
  it("renders the meeting title", () => {
    render(<MeetingCard meeting={makeMeeting()} />);
    expect(screen.getByText("Weekly Standup")).toBeInTheDocument();
  });

  it("formats duration as minutes and seconds", () => {
    render(<MeetingCard meeting={makeMeeting({ duration_seconds: 185 })} />);
    expect(screen.getByText(/3m 05s/)).toBeInTheDocument();
  });

  it("shows a placeholder when duration is null", () => {
    render(<MeetingCard meeting={makeMeeting({ duration_seconds: null })} />);
    expect(screen.getByText(/--/)).toBeInTheDocument();
  });

  it("links to the meeting detail page", () => {
    render(<MeetingCard meeting={makeMeeting({ id: "abc-123" })} />);
    expect(screen.getByRole("link")).toHaveAttribute("href", "/meetings/abc-123");
  });

  it("shows the failure reason for a FAILED meeting", () => {
    render(
      <MeetingCard
        meeting={makeMeeting({ status: "FAILED", failure_reason: "Transcription service unavailable." })}
      />
    );
    expect(screen.getByText("Transcription service unavailable.")).toBeInTheDocument();
  });

  it("does not show a failure reason for a COMPLETED meeting", () => {
    render(<MeetingCard meeting={makeMeeting({ status: "COMPLETED" })} />);
    expect(screen.queryByText(/unavailable/)).not.toBeInTheDocument();
  });
});
