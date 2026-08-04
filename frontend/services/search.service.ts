import { apiFetch } from "@/lib/api-client";
import type { SearchResponse } from "@/types/api";

export const searchService = {
  search(query: string, topK = 10) {
    const params = new URLSearchParams({ q: query, top_k: String(topK) });
    return apiFetch<SearchResponse>(`/api/search?${params.toString()}`);
  },
};
