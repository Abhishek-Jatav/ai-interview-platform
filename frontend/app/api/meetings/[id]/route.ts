import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/backend-fetch";
import { requireAccessToken } from "@/lib/require-access-token";

type RouteContext = {
  params: Promise<{ id: string }>;
};

export async function GET(request: NextRequest, { params }: RouteContext) {
  const auth = requireAccessToken(request);

  if ("unauthorized" in auth) {
    return auth.unauthorized;
  }

  const { id } = await params;

  const response = await backendFetch(`/meetings/${id}`, {
    accessToken: auth.token,
  });

  const body = await response.text();

  return new NextResponse(body, {
    status: response.status,
    headers: {
      "Content-Type": "application/json",
    },
  });
}

export async function DELETE(request: NextRequest, { params }: RouteContext) {
  const auth = requireAccessToken(request);

  if ("unauthorized" in auth) {
    return auth.unauthorized;
  }

  const { id } = await params;

  const response = await backendFetch(`/meetings/${id}`, {
    method: "DELETE",
    accessToken: auth.token,
  });

  if (response.status === 204) {
    return new NextResponse(null, { status: 204 });
  }

  const body = await response.text();

  return new NextResponse(body, {
    status: response.status,
    headers: {
      "Content-Type": "application/json",
    },
  });
}
