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

/**
 * Calls our own Next.js proxy routes (never the FastAPI backend directly
 * -- Architecture.md -> Proxy Rule). Cookies are sent automatically since
 * these are same-origin requests.
 */
export async function apiFetch<T>(path: string, options: ClientFetchOptions = {}): Promise<T> {
  const { body, headers, ...rest } = options;

  const finalHeaders = new Headers(headers);
  let finalBody: BodyInit | null | undefined;

  if (body !== null && body !== undefined && !(body instanceof FormData) && typeof body !== "string") {
    finalHeaders.set("Content-Type", "application/json");
    finalBody = JSON.stringify(body);
  } else {
    finalBody = body as BodyInit | null | undefined;
  }

  const response = await fetch(path, {
    ...rest,
    headers: finalHeaders,
    body: finalBody,
    credentials: "same-origin",
  });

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
