import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE, REFRESH_TOKEN_COOKIE } from "@/lib/auth-cookies";
import { backendFetch } from "@/lib/backend-fetch";

export async function POST(request: NextRequest) {
  const accessToken = request.cookies.get(ACCESS_TOKEN_COOKIE)?.value;

  if (accessToken) {
    // Best-effort: if the backend call fails (e.g. token already expired),
    // we still clear the cookies below -- logout must always succeed from
    // the user's perspective.
    await backendFetch("/auth/logout", { method: "POST", accessToken }).catch(() => undefined);
  }

  const response = NextResponse.json({ success: true });
  response.cookies.delete(ACCESS_TOKEN_COOKIE);
  response.cookies.delete(REFRESH_TOKEN_COOKIE);
  return response;
}
