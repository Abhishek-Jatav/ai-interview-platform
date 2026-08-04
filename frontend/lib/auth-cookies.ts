import "server-only";

export const ACCESS_TOKEN_COOKIE = "ami_access_token";
export const REFRESH_TOKEN_COOKIE = "ami_refresh_token";

export const ACCESS_TOKEN_MAX_AGE_SECONDS = 30 * 60; // matches backend ACCESS_TOKEN_EXPIRE_MINUTES default
export const REFRESH_TOKEN_MAX_AGE_SECONDS = 7 * 24 * 60 * 60; // matches backend REFRESH_TOKEN_EXPIRE_DAYS default

export function authCookieOptions(maxAge: number) {
  return {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
    maxAge,
  };
}
