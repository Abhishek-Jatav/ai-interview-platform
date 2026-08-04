import { apiFetch } from "@/lib/api-client";
import type { Meeting, MeetingDetail, MeetingListResponse } from "@/types/api";

export const meetingService = {
  list(params: { limit?: number; offset?: number } = {}) {
    const query = new URLSearchParams();
    if (params.limit) query.set("limit", String(params.limit));
    if (params.offset) query.set("offset", String(params.offset));
    const suffix = query.toString() ? `?${query.toString()}` : "";
    return apiFetch<MeetingListResponse>(`/api/meetings${suffix}`);
  },

  get(id: string) {
    return apiFetch<Meeting>(`/api/meetings/${id}`);
  },

  getDetail(id: string) {
    return apiFetch<MeetingDetail>(`/api/meetings/${id}/detail`);
  },

  upload(file: File, title?: string) {
    const formData = new FormData();
    formData.append("file", file);
    if (title) formData.append("title", title);
    return apiFetch<Meeting>("/api/meetings", { method: "POST", body: formData });
  },

  remove(id: string) {
    return apiFetch<void>(`/api/meetings/${id}`, { method: "DELETE" });
  },

  getDownloadUrl(id: string) {
    return apiFetch<{ url: string; expires_in_seconds: number }>(`/api/meetings/${id}/download-url`);
  },
};
