import type { HTMLAttributes } from "react";

import { cn } from "@/utils/cn";

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-card border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-sm",
        className
      )}
      {...props}
    />
  );
}
