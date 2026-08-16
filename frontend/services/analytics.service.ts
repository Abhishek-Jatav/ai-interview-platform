import { apiFetch } from "@/lib/api-client";
import type { Analytics } from "@/types/api";

export const analyticsService = {
  get() {
    return apiFetch<Analytics>("/api/analytics");
  },
};
