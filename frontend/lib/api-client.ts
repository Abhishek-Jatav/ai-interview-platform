"use client";

import type { ApiErrorBody } from "@/types/api";

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

interface ClientFetchOptions extends Omit<RequestInit, "body"> {
  body?: BodyInit | object | null;
}

// Avoid infinite refresh loops: never attempt a silent refresh in
// response to a 401 from the auth endpoints themselves.
const NO_REFRESH_RETRY_PATHS = ["/api/auth/login", "/api/auth/register", "/api/auth/refresh", "/api/auth/logout"];

let refreshInFlight: Promise<boolean> | null = null;

async function attemptSilentRefresh(): Promise<boolean> {
  if (!refreshInFlight) {
    refreshInFlight = fetch("/api/auth/refresh", { method: "POST", credentials: "same-origin" })
      .then((res) => res.ok)
      .catch(() => false)
      .finally(() => {
        refreshInFlight = null;
      });
  }
  return refreshInFlight;
}

function buildRequest(options: ClientFetchOptions): { headers: Headers; body: BodyInit | null | undefined } {
  const { body, headers } = options;
  const finalHeaders = new Headers(headers);
  let finalBody: BodyInit | null | undefined;

  if (body !== null && body !== undefined && !(body instanceof FormData) && typeof body !== "string") {
    finalHeaders.set("Content-Type", "application/json");
    finalBody = JSON.stringify(body);
  } else {
    finalBody = body as BodyInit | null | undefined;
  }

  return { headers: finalHeaders, body: finalBody };
}

/**
 * Calls our own Next.js proxy routes (never the FastAPI backend directly
 * -- Architecture.md -> Proxy Rule). Cookies are sent automatically since
 * these are same-origin requests. On a 401 from a non-auth endpoint, this
 * silently attempts one token refresh + retry before giving up -- so a
 * user's session survives their 30-minute access token expiring without
 * forcing a full re-login (PRD.md -> "Refresh authentication where
 * required").
 */
export async function apiFetch<T>(path: string, options: ClientFetchOptions = {}): Promise<T> {
  const { headers, body } = buildRequest(options);
  const response = await fetch(path, { ...options, headers, body, credentials: "same-origin" });

  if (response.status === 401 && !NO_REFRESH_RETRY_PATHS.some((p) => path.startsWith(p))) {
    const refreshed = await attemptSilentRefresh();
    if (refreshed) {
      const retry = buildRequest(options);
      const retryResponse = await fetch(path, { ...options, ...retry, credentials: "same-origin" });
      return parseResponse<T>(retryResponse);
    }
  }

  return parseResponse<T>(response);
}

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let parsed: ApiErrorBody | null = null;
    try {
      parsed = (await response.json()) as ApiErrorBody;
    } catch {
      // fall through to generic message
    }
    throw new ApiError(
      response.status,
      parsed?.error?.code ?? "UNKNOWN_ERROR",
      parsed?.error?.message ?? "Something went wrong. Please try again."
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
