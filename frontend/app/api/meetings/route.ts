import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";
import { requireAccessToken } from "@/lib/require-access-token";

async function forward(response: Response) {
  const body = await response.text();
  return new NextResponse(body, {
    status: response.status,
    headers: { "Content-Type": "application/json" },
  });
}

function unreachable() {
  return NextResponse.json(
    {
      error: {
        code: "BACKEND_UNREACHABLE",
        message: "Can't reach the server. Is the backend running?",
      },
    },
    { status: 502 },
  );
}

// list meetings
export async function GET(request: NextRequest) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  try {
    return await forward(
      await backendFetch(`/meetings${request.nextUrl.search}`, {
        accessToken: auth.token,
      }),
    );
  } catch {
    return unreachable();
  }
}

// upload a meeting
export async function POST(request: NextRequest) {
  const auth = requireAccessToken(request);
  if ("unauthorized" in auth) return auth.unauthorized;

  try {
    const formData = await request.formData();
    return await forward(
      await backendFetch("/meetings", {
        method: "POST",
        accessToken: auth.token,
        body: formData,
      }),
    );
  } catch {
    return unreachable();
  }
}
