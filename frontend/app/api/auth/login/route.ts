import { NextRequest, NextResponse } from "next/server";

import {
  ACCESS_TOKEN_COOKIE,
  ACCESS_TOKEN_MAX_AGE_SECONDS,
  REFRESH_TOKEN_COOKIE,
  REFRESH_TOKEN_MAX_AGE_SECONDS,
  authCookieOptions,
} from "@/lib/auth-cookies";
import { BackendApiError, backendFetchJson } from "@/lib/backend-fetch";
import type { User } from "@/types/api";

interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export async function POST(request: NextRequest) {
  const payload = await request.json();

  try {
    const tokens = await backendFetchJson<TokenResponse>("/auth/login", {
      method: "POST",
      body: payload,
    });

    const user = await backendFetchJson<User>("/auth/me", {
      accessToken: tokens.access_token,
    });

    const response = NextResponse.json(user, { status: 200 });
    response.cookies.set(ACCESS_TOKEN_COOKIE, tokens.access_token, authCookieOptions(ACCESS_TOKEN_MAX_AGE_SECONDS));
    response.cookies.set(REFRESH_TOKEN_COOKIE, tokens.refresh_token, authCookieOptions(REFRESH_TOKEN_MAX_AGE_SECONDS));
    return response;
  } catch (error) {
    if (error instanceof BackendApiError) {
      return NextResponse.json({ error: { code: error.code, message: error.message } }, { status: error.status });
    }
    return NextResponse.json(
      { error: { code: "PROXY_ERROR", message: "Could not reach the server. Please try again." } },
      { status: 502 }
    );
  }
}
