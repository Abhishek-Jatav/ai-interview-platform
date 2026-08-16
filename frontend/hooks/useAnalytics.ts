"use client";

import { useCallback, useEffect, useState } from "react";

import { analyticsService } from "@/services/analytics.service";
import type { Analytics } from "@/types/api";

export function useAnalytics() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAnalytics = useCallback(async () => {
    try {
      const data = await analyticsService.get();
      setAnalytics(data);
      setError(null);
    } catch {
      setError("Couldn't load your analytics. Please try refreshing.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalytics();
  }, [fetchAnalytics]);

  return { analytics, isLoading, error, refetch: fetchAnalytics };
}
