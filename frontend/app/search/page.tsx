"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Waveform } from "@/components/ui/Waveform";
import { ApiError } from "@/lib/api-client";
import { searchService } from "@/services/search.service";
import type { SearchResultItem } from "@/types/api";

function formatTimestamp(seconds: number): string {
  const minutes = Math.floor(seconds / 60);
  const remaining = Math.floor(seconds % 60);
  return `${minutes.toString().padStart(2, "0")}:${remaining.toString().padStart(2, "0")}`;
}

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResultItem[] | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;

    setIsSearching(true);
    setError(null);
    try {
      const response = await searchService.search(query);
      setResults(response.results);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Search failed. Please try again.");
    } finally {
      setIsSearching(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">Search your meetings</h1>
        <p className="mt-1 text-sm text-[var(--color-muted)]">
          Ask in plain language, e.g. &ldquo;What did we decide about pricing?&rdquo;
        </p>
      </div>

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
          <p className="text-sm text-[var(--color-muted)]">No matching results found.</p>
        ) : (
          <div className="flex flex-col gap-3">
            {results.map((result, index) => (
              <Link key={index} href={`/meetings/${result.meeting_id}`}>
                <Card className="transition-colors hover:border-amber-500/50">
                  <div className="flex items-start justify-between gap-3">
                    <p className="text-sm text-[var(--color-text)]">{result.chunk_text}</p>
                    <span className="flex-shrink-0 font-mono text-xs text-[var(--color-muted)]">
                      {(result.similarity_score * 100).toFixed(0)}% match
                    </span>
                  </div>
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
