import { NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const res = await backendFetch("/health", {
      signal: AbortSignal.timeout(8000),
    });
    return NextResponse.json({ ready: res.ok }, { status: res.ok ? 200 : 503 });
  } catch {
    return NextResponse.json({ ready: false }, { status: 503 });
  }
}
