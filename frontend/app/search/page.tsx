"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Waveform } from "@/components/ui/Waveform";
import { useMeetings } from "@/hooks/useMeetings";
import { apiFetch, ApiError } from "@/lib/api-client";
import type { SearchResponse, SearchResultItem } from "@/types/api";

function formatTimestamp(seconds: number): string {
  const minutes = Math.floor(seconds / 60);
  const remaining = Math.floor(seconds % 60);
  return `${minutes.toString().padStart(2, "0")}:${remaining.toString().padStart(2, "0")}`;
}

// show only the sentences that mention the searched words
function matchingLines(text: string, query: string): string {
  const sentences = text.split(/(?<=[.!?])\s+/);
  const words = query
    .toLowerCase()
    .split(/\W+/)
    .filter((word) => word.length > 2);
  const found = sentences.filter((line) =>
    words.some((word) => line.toLowerCase().includes(word)),
  );
  return (found.length > 0 ? found : sentences).slice(0, 2).join(" ");
}

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [meetingId, setMeetingId] = useState("");
  const { meetings } = useMeetings();
  const [results, setResults] = useState<SearchResultItem[] | null>(null);
  const [answer, setAnswer] = useState<string | null>(null);
  const [searched, setSearched] = useState("");
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;

    setIsSearching(true);
    setError(null);
    try {
      const params = new URLSearchParams({ q: query, top_k: "10" });
      if (meetingId) params.set("meeting_id", meetingId);
      const response = await apiFetch<SearchResponse>(`/api/search?${params.toString()}`);
      setResults(response.results);
      setAnswer((response as { answer?: string | null }).answer ?? null);
      setSearched(query);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Search failed. Please try again.",
      );
    } finally {
      setIsSearching(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">
          Search your meetings
        </h1>
        <p className="mt-1 text-sm text-[var(--color-muted)]">
          Ask in plain language, e.g. &ldquo;What did we decide about
          pricing?&rdquo;
        </p>
      </div>

      <label className="flex flex-col gap-1 text-sm text-[var(--color-muted)]">
        Choose a meeting
        <select
          value={meetingId}
          onChange={(e) => {
            setMeetingId(e.target.value);
            setResults(null);
          }}
          className="rounded-card border border-[var(--color-border)] bg-transparent p-2 text-[var(--color-text)]"
        >
          <option value="" className="text-black">All meetings</option>
          {meetings
            .filter((meeting) => meeting.status === "COMPLETED")
            .map((meeting) => (
              <option key={meeting.id} value={meeting.id} className="text-black">
                {meeting.title} ({new Date(meeting.created_at).toLocaleDateString()})
              </option>
            ))}
        </select>
      </label>

      <form onSubmit={handleSubmit} className="flex gap-3">
        <div className="flex-1">
          <Input
            label="Search query"
            name="query"
            className="sr-only:not-sr-only"
            placeholder="What did we decide about pricing?"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
        <div className="flex items-end">
          <Button type="submit" isLoading={isSearching}>
            Search
          </Button>
        </div>
      </form>

      {isSearching ? (
        <div className="flex justify-center py-12">
          <Waveform label="Searching your meetings..." />
        </div>
      ) : null}

      {error ? <p className="text-sm text-rose-500">{error}</p> : null}

      {!isSearching && results !== null ? (
        results.length === 0 ? (
          <p className="text-sm text-[var(--color-muted)]">
            No matching results found.
          </p>
        ) : (
          <div className="flex flex-col gap-3">
            <Card className="border-amber-500/50">
              <p className="font-mono text-xs uppercase text-amber-500">
                AI answer
              </p>
              <p className="mt-2 text-[var(--color-text)]">
                {answer ?? "AI is busy right now. Here are the matching lines."}
              </p>
            </Card>
            <p className="text-sm text-[var(--color-muted)]">
              Sources (click to open the meeting)
            </p>
            {results.slice(0, 3).map((result, index) => (
              <Link key={index} href={`/meetings/${result.meeting_id}`}>
                <Card className="transition-colors hover:border-amber-500/50">
                  <p className="text-sm text-[var(--color-text)]">
                    {matchingLines(result.chunk_text, searched)}
                  </p>
                  {result.timestamp_seconds !== null ? (
                    <p className="mt-2 font-mono text-xs text-[var(--color-muted)]">
                      at {formatTimestamp(result.timestamp_seconds)}
                    </p>
                  ) : null}
                </Card>
              </Link>
            ))}
          </div>
        )
      ) : null}
    </div>
  );
}
