import { forwardRef, type ButtonHTMLAttributes } from "react";

import { Waveform } from "@/components/ui/Waveform";
import { cn } from "@/utils/cn";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  isLoading?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", isLoading = false, disabled, children, ...props }, ref) => {
    return (
      <button
        ref={ref}
        disabled={disabled || isLoading}
        className={cn(
          "inline-flex items-center justify-center gap-2 rounded-card px-4 py-2 text-sm font-medium transition-colors",
          "disabled:cursor-not-allowed disabled:opacity-60",
          variant === "primary" && "bg-amber-500 text-ink-950 hover:bg-amber-400",
          variant === "secondary" &&
            "border border-[var(--color-border)] bg-transparent text-[var(--color-text)] hover:bg-ink-800/5 dark:hover:bg-bone-50/5",
          variant === "ghost" && "text-[var(--color-text)] hover:bg-ink-800/5 dark:hover:bg-bone-50/5",
          variant === "danger" && "bg-rose-500 text-white hover:bg-rose-600",
          className
        )}
        {...props}
      >
        {isLoading ? <Waveform size="sm" state="active" /> : null}
        {children}
      </button>
    );
  }
);

Button.displayName = "Button";
