import "server-only";

import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE } from "@/lib/auth-cookies";

export function requireAccessToken(request: NextRequest): { token: string } | { unauthorized: NextResponse } {
  const token = request.cookies.get(ACCESS_TOKEN_COOKIE)?.value;
  if (!token) {
    return {
      unauthorized: NextResponse.json(
        { error: { code: "UNAUTHORIZED", message: "Please sign in to continue." } },
        { status: 401 }
      ),
    };
  }
  return { token };
}
