import type { Transcript } from "@/types/api";

function List({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div>
      <h3 className="font-display text-sm font-semibold uppercase tracking-wide text-[var(--color-muted)]">{title}</h3>
      <ul className="mt-2 flex flex-col gap-1.5">
        {items.map((item, index) => (
          <li key={index} className="flex gap-2 text-sm text-[var(--color-text)]">
            <span className="mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-amber-500" />
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function SummaryTab({ transcript }: { transcript: Transcript }) {
  if (!transcript.summary_overview) {
    return <p className="text-sm text-[var(--color-muted)]">No summary is available for this meeting.</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <p className="text-base leading-relaxed text-[var(--color-text)]">{transcript.summary_overview}</p>
      <List title="Main topics" items={transcript.summary_main_topics ?? []} />
      <List title="Discussion points" items={transcript.summary_discussion_points ?? []} />
      <List title="Conclusions" items={transcript.summary_conclusions ?? []} />
      <List title="Key takeaways" items={transcript.summary_key_takeaways ?? []} />
    </div>
  );
}
