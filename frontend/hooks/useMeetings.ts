"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { meetingService } from "@/services/meeting.service";
import type { Meeting } from "@/types/api";

const POLL_INTERVAL_MS = 5000;

export function useMeetings() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const fetchMeetings = useCallback(async () => {
    try {
      const response = await meetingService.list({ limit: 100 });
      setMeetings(response.meetings);
      setTotal(response.total);
      setError(null);
    } catch {
      setError("Couldn't load your meetings. Please try refreshing.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMeetings();
  }, [fetchMeetings]);

  // Poll while anything is still UPLOADED/PROCESSING so status updates
  // (and eventually the transcript/summary) show up without a manual
  // refresh (PRD.md -> "users should not need to keep the browser open",
  // but while they're on this page, keep it live).
  useEffect(() => {
    const hasActiveWork = meetings.some((m) => m.status === "UPLOADED" || m.status === "PROCESSING");

    if (hasActiveWork && !pollRef.current) {
      pollRef.current = setInterval(fetchMeetings, POLL_INTERVAL_MS);
    } else if (!hasActiveWork && pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }

    return () => {
      if (pollRef.current) {
        clearInterval(pollRef.current);
        pollRef.current = null;
      }
    };
  }, [meetings, fetchMeetings]);

  return { meetings, total, isLoading, error, refetch: fetchMeetings };
}
