import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatsSummary } from "@/components/dashboard/StatsSummary";
import type { Analytics } from "@/types/api";

function makeAnalytics(overrides: Partial<Analytics> = {}): Analytics {
  return {
    total_meetings: 10,
    uploaded_meetings: 1,
    processing_meetings: 2,
    completed_meetings: 6,
    failed_meetings: 1,
    total_duration_seconds: 3600,
    search_count: 5,
    member_since: "2026-01-01T00:00:00Z",
    most_recent_meeting_at: "2026-02-01T00:00:00Z",
    ...overrides,
  };
}

describe("StatsSummary", () => {
  it("renders total, completed, and failed counts directly from analytics", () => {
    render(<StatsSummary analytics={makeAnalytics()} />);

    expect(screen.getByText("10")).toBeInTheDocument(); // total
    expect(screen.getByText("6")).toBeInTheDocument(); // completed
    expect(screen.getByText("1")).toBeInTheDocument(); // failed (also matches uploaded, but at least one 1 renders)
  });

  it("combines uploaded + processing into a single Processing figure", () => {
    render(<StatsSummary analytics={makeAnalytics({ uploaded_meetings: 3, processing_meetings: 4 })} />);

    // 3 + 4 = 7 should appear as the "Processing" stat.
    expect(screen.getByText("7")).toBeInTheDocument();
  });

  it("renders all four labels", () => {
    render(<StatsSummary analytics={makeAnalytics()} />);

    expect(screen.getByText("Total meetings")).toBeInTheDocument();
    expect(screen.getByText("Completed")).toBeInTheDocument();
    expect(screen.getByText("Processing")).toBeInTheDocument();
    expect(screen.getByText("Failed")).toBeInTheDocument();
  });
});
