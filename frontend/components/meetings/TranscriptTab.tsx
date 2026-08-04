import type { Transcript } from "@/types/api";

function formatTimestamp(seconds: number): string {
  const minutes = Math.floor(seconds / 60);
  const remaining = Math.floor(seconds % 60);
  return `${minutes.toString().padStart(2, "0")}:${remaining.toString().padStart(2, "0")}`;
}

export function TranscriptTab({ transcript }: { transcript: Transcript }) {
  if (!transcript.segments || transcript.segments.length === 0) {
    return <p className="whitespace-pre-wrap text-sm leading-relaxed text-[var(--color-text)]">{transcript.full_text}</p>;
  }

  return (
    <div className="flex flex-col gap-3">
      {transcript.segments.map((segment, index) => (
        <div key={index} className="flex gap-4">
          <span className="mt-0.5 flex-shrink-0 font-mono text-xs text-[var(--color-muted)]">
            {formatTimestamp(segment.start)}
          </span>
          <p className="text-sm leading-relaxed text-[var(--color-text)]">
            {segment.speaker ? <span className="font-medium">{segment.speaker}: </span> : null}
            {segment.text}
          </p>
        </div>
      ))}
    </div>
  );
}
