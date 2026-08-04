import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";
import { requireAccessToken } from "@/lib/require-access-token";

export async function GET(request: NextRequest) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  const search = request.nextUrl.search;
  const response = await backendFetch(`/meetings${search}`, { accessToken: auth.token });
  const body = await response.text();
  return new NextResponse(body, { status: response.status, headers: { "Content-Type": "application/json" } });
}

export async function POST(request: NextRequest) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  // Pass the multipart form data straight through to FastAPI -- it already
  // validates file type/size (Rules.md -> File Upload Rules), so the proxy
  // doesn't need to duplicate that logic.
  const formData = await request.formData();

  const response = await backendFetch("/meetings", {
    method: "POST",
    accessToken: auth.token,
    body: formData,
  });
  const body = await response.text();
  return new NextResponse(body, { status: response.status, headers: { "Content-Type": "application/json" } });
}
