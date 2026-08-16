import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";
import { requireAccessToken } from "@/lib/require-access-token";

export async function GET(request: NextRequest) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  const response = await backendFetch("/analytics", { accessToken: auth.token });
  const body = await response.text();
  return new NextResponse(body, { status: response.status, headers: { "Content-Type": "application/json" } });
}
