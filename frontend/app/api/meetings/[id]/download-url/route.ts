import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";
import { requireAccessToken } from "@/lib/require-access-token";

export async function GET(request: NextRequest, { params }: { params: Promise<{ id: string }> }) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  const { id } = await params;
  const response = await backendFetch(`/meetings/${id}/download-url`, { accessToken: auth.token });
  const body = await response.text();
  return new NextResponse(body, { status: response.status, headers: { "Content-Type": "application/json" } });
}
