import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE } from "@/lib/auth-cookies";
import { BackendApiError, backendFetchJson } from "@/lib/backend-fetch";
import type { User } from "@/types/api";

export async function GET(request: NextRequest) {
  const accessToken = request.cookies.get(ACCESS_TOKEN_COOKIE)?.value;

  if (!accessToken) {
    return NextResponse.json({ error: { code: "UNAUTHORIZED", message: "Not signed in." } }, { status: 401 });
  }

  try {
    const user = await backendFetchJson<User>("/auth/me", { accessToken });
    return NextResponse.json(user);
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
