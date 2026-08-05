import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ToastProvider, useToast } from "@/context/ToastContext";

function TestHarness() {
  const { showToast } = useToast();
  return (
    <div>
      <button onClick={() => showToast("Meeting uploaded successfully", "success")}>Show success</button>
      <button onClick={() => showToast("Something went wrong", "error")}>Show error</button>
    </div>
  );
}

describe("ToastContext", () => {
  beforeEach(() => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("shows a toast when showToast is called", async () => {
    const user = userEvent.setup({ delay: null });
    render(
      <ToastProvider>
        <TestHarness />
      </ToastProvider>
    );

    await user.click(screen.getByText("Show success"));

    expect(screen.getByText("Meeting uploaded successfully")).toBeInTheDocument();
  });

  it("can show multiple toasts at once", async () => {
    const user = userEvent.setup({ delay: null });
    render(
      <ToastProvider>
        <TestHarness />
      </ToastProvider>
    );

    await user.click(screen.getByText("Show success"));
    await user.click(screen.getByText("Show error"));

    expect(screen.getByText("Meeting uploaded successfully")).toBeInTheDocument();
    expect(screen.getByText("Something went wrong")).toBeInTheDocument();
  });

  it("auto-dismisses a toast after the timeout", async () => {
    const user = userEvent.setup({ delay: null });
    render(
      <ToastProvider>
        <TestHarness />
      </ToastProvider>
    );

    await user.click(screen.getByText("Show success"));
    expect(screen.getByText("Meeting uploaded successfully")).toBeInTheDocument();

    act(() => {
      vi.advanceTimersByTime(5000);
    });

    expect(screen.queryByText("Meeting uploaded successfully")).not.toBeInTheDocument();
  });

  it("throws a helpful error when useToast is used outside a ToastProvider", () => {
    // Suppress React's expected console.error for this intentional error case.
    const consoleSpy = vi.spyOn(console, "error").mockImplementation(() => {});

    expect(() => render(<TestHarness />)).toThrow("useToast must be used within a ToastProvider");

    consoleSpy.mockRestore();
  });
});
