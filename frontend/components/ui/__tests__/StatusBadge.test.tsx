import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatusBadge } from "@/components/ui/StatusBadge";
import type { MeetingStatus } from "@/types/api";

describe("StatusBadge", () => {
  const cases: { status: MeetingStatus; label: string }[] = [
    { status: "UPLOADED", label: "Uploaded" },
    { status: "PROCESSING", label: "Processing" },
    { status: "COMPLETED", label: "Completed" },
    { status: "FAILED", label: "Failed" },
  ];

  it.each(cases)("renders the correct label for $status", ({ status, label }) => {
    render(<StatusBadge status={status} />);
    expect(screen.getByText(label)).toBeInTheDocument();
  });

  it("shows the animated waveform only for PROCESSING", () => {
    const { rerender } = render(<StatusBadge status="PROCESSING" />);
    expect(screen.getByRole("status")).toBeInTheDocument();

    rerender(<StatusBadge status="COMPLETED" />);
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });
});
