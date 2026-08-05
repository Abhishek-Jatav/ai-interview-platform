import { NextRequest, NextResponse } from "next/server";

import {
  ACCESS_TOKEN_COOKIE,
  ACCESS_TOKEN_MAX_AGE_SECONDS,
  REFRESH_TOKEN_COOKIE,
  authCookieOptions,
} from "@/lib/auth-cookies";
import { BackendApiError, backendFetchJson } from "@/lib/backend-fetch";

interface AccessTokenResponse {
  access_token: string;
  token_type: string;
}

export async function POST(request: NextRequest) {
  const refreshToken = request.cookies.get(REFRESH_TOKEN_COOKIE)?.value;

  if (!refreshToken) {
    return NextResponse.json({ error: { code: "UNAUTHORIZED", message: "No refresh token." } }, { status: 401 });
  }

  try {
    const tokens = await backendFetchJson<AccessTokenResponse>("/auth/refresh", {
      method: "POST",
      body: { refresh_token: refreshToken },
    });

    const response = NextResponse.json({ success: true });
    response.cookies.set(ACCESS_TOKEN_COOKIE, tokens.access_token, authCookieOptions(ACCESS_TOKEN_MAX_AGE_SECONDS));
    return response;
  } catch (error) {
    const response = NextResponse.json(
      { error: { code: "UNAUTHORIZED", message: "Session expired. Please log in again." } },
      { status: 401 }
    );
    if (error instanceof BackendApiError) {
      // Refresh token itself is invalid/expired -- clear both cookies so
      // the client cleanly falls back to the login page instead of
      // retrying forever with a dead refresh token.
      response.cookies.delete(ACCESS_TOKEN_COOKIE);
      response.cookies.delete(REFRESH_TOKEN_COOKIE);
    }
    return response;
  }
}
