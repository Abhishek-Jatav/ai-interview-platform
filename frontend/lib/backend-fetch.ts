import "server-only";

import type { ApiErrorBody } from "@/types/api";

const BACKEND_API_URL = process.env.BACKEND_API_URL ?? "http://localhost:8000/api/v1";

export class BackendApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

interface BackendFetchOptions extends Omit<RequestInit, "body"> {
  accessToken?: string;
  body?: BodyInit | object | null;
}

/**
 * Server-only fetch to the FastAPI backend. Route handlers are the ONLY
 * place this should be called from -- the browser never talks to FastAPI
 * directly (Architecture.md -> Frontend API Communication / Proxy Rule).
 */
export async function backendFetch(path: string, options: BackendFetchOptions = {}): Promise<Response> {
  const { accessToken, body, headers, ...rest } = options;

  const finalHeaders = new Headers(headers);
  if (accessToken) {
    finalHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  let finalBody: BodyInit | null | undefined;
  if (body !== null && body !== undefined && !(body instanceof FormData) && typeof body !== "string") {
    finalHeaders.set("Content-Type", "application/json");
    finalBody = JSON.stringify(body);
  } else {
    finalBody = body as BodyInit | null | undefined;
  }

  return fetch(`${BACKEND_API_URL}${path}`, {
    ...rest,
    headers: finalHeaders,
    body: finalBody,
    cache: "no-store",
  });
}

/**
 * Calls the backend and throws BackendApiError for non-2xx responses,
 * parsing the predictable {"error": {"code", "message"}} shape
 * (Architecture.md -> Error Flow).
 */
export async function backendFetchJson<T>(path: string, options: BackendFetchOptions = {}): Promise<T> {
  const response = await backendFetch(path, options);

  if (!response.ok) {
    let body: ApiErrorBody | null = null;
    try {
      body = (await response.json()) as ApiErrorBody;
    } catch {
      // Non-JSON error body -- fall through to a generic message below.
    }
    throw new BackendApiError(
      response.status,
      body?.error?.code ?? "UNKNOWN_ERROR",
      body?.error?.message ?? "Something went wrong. Please try again."
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
