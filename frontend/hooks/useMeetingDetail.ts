"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { meetingService } from "@/services/meeting.service";
import type { MeetingDetail } from "@/types/api";

const POLL_INTERVAL_MS = 4000;

export function useMeetingDetail(meetingId: string) {
  const [meeting, setMeeting] = useState<MeetingDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const fetchDetail = useCallback(async () => {
    try {
      const detail = await meetingService.getDetail(meetingId);
      setMeeting(detail);
      setError(null);
    } catch {
      setError("Couldn't load this meeting.");
    } finally {
      setIsLoading(false);
    }
  }, [meetingId]);

  useEffect(() => {
    fetchDetail();
  }, [fetchDetail]);

  useEffect(() => {
    const isActive = meeting?.status === "UPLOADED" || meeting?.status === "PROCESSING";

    if (isActive && !pollRef.current) {
      pollRef.current = setInterval(fetchDetail, POLL_INTERVAL_MS);
    } else if (!isActive && pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }

    return () => {
      if (pollRef.current) {
        clearInterval(pollRef.current);
        pollRef.current = null;
      }
    };
  }, [meeting?.status, fetchDetail]);

  return { meeting, isLoading, error, refetch: fetchDetail };
}
