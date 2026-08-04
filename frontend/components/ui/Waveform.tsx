import { cn } from "@/utils/cn";

interface WaveformProps {
  /** "active" pulses (e.g. while a meeting is PROCESSING); "idle" gently breathes. */
  state?: "active" | "idle";
  size?: "sm" | "md";
  className?: string;
  label?: string;
}

const BAR_DELAYS_MS = [0, 120, 240, 360, 480];

/**
 * A small animated waveform used throughout the app as the loading /
 * processing indicator -- ties the "turning audio into insight" concept
 * directly into the UI instead of a generic spinner (see Design.md).
 */
export function Waveform({ state = "active", size = "md", className, label }: WaveformProps) {
  const barHeight = size === "sm" ? "h-3" : "h-5";
  const barWidth = size === "sm" ? "w-0.5" : "w-1";

  return (
    <span className={cn("inline-flex items-center gap-2", className)} role="status" aria-label={label ?? "Loading"}>
      <span className={cn("flex items-end gap-0.5", barHeight)}>
        {BAR_DELAYS_MS.map((delay, index) => (
          <span
            key={index}
            className={cn(
              barWidth,
              "h-full origin-bottom rounded-full bg-amber-500",
              state === "active" ? "animate-waveform-active" : "animate-waveform-idle"
            )}
            style={{ animationDelay: `${delay}ms` }}
          />
        ))}
      </span>
      {label ? <span className="text-sm text-[var(--color-muted)]">{label}</span> : null}
    </span>
  );
}
