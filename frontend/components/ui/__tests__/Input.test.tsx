import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { Input } from "@/components/ui/Input";

describe("Input", () => {
  it("renders a label associated with the input", () => {
    render(<Input label="Email" name="email" value="" onChange={() => {}} />);

    const input = screen.getByLabelText("Email");
    expect(input).toBeInTheDocument();
  });

  it("calls onChange as the user types", async () => {
    const onChange = vi.fn();
    render(<Input label="Email" name="email" value="" onChange={onChange} />);

    await userEvent.type(screen.getByLabelText("Email"), "a");

    expect(onChange).toHaveBeenCalled();
  });

  it("shows an error message and marks the input as invalid", () => {
    render(<Input label="Password" name="password" value="" onChange={() => {}} error="Too short" />);

    const input = screen.getByLabelText("Password");
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByText("Too short")).toBeInTheDocument();
  });

  it("does not mark the input invalid when there's no error", () => {
    render(<Input label="Password" name="password" value="" onChange={() => {}} />);

    expect(screen.getByLabelText("Password")).toHaveAttribute("aria-invalid", "false");
  });
});
