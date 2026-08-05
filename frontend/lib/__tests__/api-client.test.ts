import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { apiFetch, ApiError } from "@/lib/api-client";

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("apiFetch", () => {
  let fetchMock: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns parsed JSON on success", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(200, { hello: "world" }));

    const result = await apiFetch<{ hello: string }>("/api/meetings");

    expect(result).toEqual({ hello: "world" });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("returns undefined for 204 No Content", async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 204 }));

    const result = await apiFetch<void>("/api/meetings/123");

    expect(result).toBeUndefined();
  });

  it("throws ApiError with the backend's error code and message on failure", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse(403, { error: { code: "MEETING_FORBIDDEN", message: "You do not have access to this meeting." } })
    );

    await expect(apiFetch("/api/meetings/123")).rejects.toMatchObject({
      status: 403,
      code: "MEETING_FORBIDDEN",
      message: "You do not have access to this meeting.",
    });
  });

  it("falls back to a generic error when the error body isn't valid JSON", async () => {
    fetchMock.mockResolvedValueOnce(new Response("<html>502 Bad Gateway</html>", { status: 502 }));

    await expect(apiFetch("/api/meetings")).rejects.toMatchObject({
      status: 502,
      code: "UNKNOWN_ERROR",
    });
  });

  it("JSON-encodes a plain object body and sets Content-Type", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(200, { ok: true }));

    await apiFetch("/api/auth/login", { method: "POST", body: { email: "a@example.com", password: "x" } });

    const [, init] = fetchMock.mock.calls[0]!;
    expect(init!.body).toBe(JSON.stringify({ email: "a@example.com", password: "x" }));
    expect((init!.headers as Headers).get("Content-Type")).toBe("application/json");
  });

  it("passes FormData through untouched (no JSON stringification)", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(201, { id: "1" }));
    const formData = new FormData();
    formData.append("file", new Blob(["data"]), "audio.mp3");

    await apiFetch("/api/meetings", { method: "POST", body: formData });

    const [, init] = fetchMock.mock.calls[0]!;
    expect(init!.body).toBe(formData);
  });

  describe("silent refresh-and-retry on 401", () => {
    it("refreshes once and retries the original request on a 401 from a non-auth endpoint", async () => {
      fetchMock
        .mockResolvedValueOnce(jsonResponse(401, { error: { code: "TOKEN_EXPIRED", message: "Expired" } })) // original request
        .mockResolvedValueOnce(new Response(JSON.stringify({ success: true }), { status: 200 })) // refresh call
        .mockResolvedValueOnce(jsonResponse(200, { meetings: [] })); // retried request

      const result = await apiFetch("/api/meetings");

      expect(result).toEqual({ meetings: [] });
      expect(fetchMock).toHaveBeenCalledTimes(3);
      expect(fetchMock.mock.calls[1]![0]).toBe("/api/auth/refresh");
    });

    it("propagates the original 401 if the refresh attempt itself fails", async () => {
      fetchMock
        .mockResolvedValueOnce(jsonResponse(401, { error: { code: "TOKEN_EXPIRED", message: "Expired" } }))
        .mockResolvedValueOnce(new Response(null, { status: 401 })); // refresh fails too

      await expect(apiFetch("/api/meetings")).rejects.toMatchObject({ status: 401, code: "TOKEN_EXPIRED" });
      expect(fetchMock).toHaveBeenCalledTimes(2);
    });

    it("does NOT attempt a refresh for a 401 from the login endpoint itself", async () => {
      fetchMock.mockResolvedValueOnce(
        jsonResponse(401, { error: { code: "INVALID_CREDENTIALS", message: "Invalid email or password." } })
      );

      await expect(apiFetch("/api/auth/login", { method: "POST", body: {} })).rejects.toMatchObject({
        code: "INVALID_CREDENTIALS",
      });
      expect(fetchMock).toHaveBeenCalledTimes(1);
    });

    it("DOES attempt a refresh for a 401 from /api/auth/me (so a page reload survives an expired access token)", async () => {
      fetchMock
        .mockResolvedValueOnce(jsonResponse(401, { error: { code: "TOKEN_EXPIRED", message: "Expired" } })) // initial /me call
        .mockResolvedValueOnce(new Response(JSON.stringify({ success: true }), { status: 200 })) // refresh call
        .mockResolvedValueOnce(jsonResponse(200, { id: "1", name: "A", email: "a@example.com" })); // retried /me call

      const result = await apiFetch("/api/auth/me");

      expect(result).toEqual({ id: "1", name: "A", email: "a@example.com" });
      expect(fetchMock.mock.calls[1]![0]).toBe("/api/auth/refresh");
    });

    it("propagates the original 401 from /me when there's no session at all (refresh also fails)", async () => {
      fetchMock
        .mockResolvedValueOnce(jsonResponse(401, { error: { code: "UNAUTHORIZED", message: "Not signed in." } }))
        .mockResolvedValueOnce(new Response(null, { status: 401 })); // no refresh cookie either

      await expect(apiFetch("/api/auth/me")).rejects.toMatchObject({ code: "UNAUTHORIZED" });
      expect(fetchMock).toHaveBeenCalledTimes(2);
    });
    it("deduplicates concurrent refresh attempts into a single in-flight call", async () => {
      let meetingsCallCount = 0;
      let refreshCallCount = 0;

      fetchMock.mockImplementation((url: string) => {
        if (url === "/api/auth/refresh") {
          refreshCallCount += 1;
          return Promise.resolve(new Response(JSON.stringify({ success: true }), { status: 200 }));
        }
        if (url === "/api/a" || url === "/api/b") {
          meetingsCallCount += 1;
          const isFirstAttempt = meetingsCallCount <= 2; // both original requests 401 first
          return Promise.resolve(
            isFirstAttempt
              ? jsonResponse(401, { error: { code: "TOKEN_EXPIRED", message: "Expired" } })
              : jsonResponse(200, { path: url })
          );
        }
        throw new Error(`Unexpected fetch to ${url}`);
      });

      const [resultA, resultB] = await Promise.all([apiFetch("/api/a"), apiFetch("/api/b")]);

      expect(resultA).toEqual({ path: "/api/a" });
      expect(resultB).toEqual({ path: "/api/b" });
      expect(refreshCallCount).toBe(1);
    });
  });
});

describe("ApiError", () => {
  it("is a real Error subclass with status/code/message", () => {
    const err = new ApiError(404, "NOT_FOUND", "Nope");
    expect(err).toBeInstanceOf(Error);
    expect(err.status).toBe(404);
    expect(err.code).toBe("NOT_FOUND");
    expect(err.message).toBe("Nope");
  });
});
