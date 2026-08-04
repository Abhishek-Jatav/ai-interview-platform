import { NextRequest, NextResponse } from "next/server";

import { BackendApiError, backendFetchJson } from "@/lib/backend-fetch";
import type { User } from "@/types/api";

export async function POST(request: NextRequest) {
  const payload = await request.json();

  try {
    const user = await backendFetchJson<User>("/auth/register", {
      method: "POST",
      body: payload,
    });
    return NextResponse.json(user, { status: 201 });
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
