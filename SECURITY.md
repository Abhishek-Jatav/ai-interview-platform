# Security Review (Phase 21)

This documents the Phase 21 review against `Rules.md`'s security requirements: what's
enforced in code (and tested), and what requires infrastructure-level configuration that
can't be verified from the codebase alone.

## Enforced in code (verified by tests)

| Requirement | Where | Tests |
|---|---|---|
| Passwords never stored plain text | `bcrypt` hashing in `app/core/security.py` | `test_auth.py` |
| JWT secret only from environment, never committed | `Settings.jwt_secret: str` (required, no default) | — |
| JWT algorithm explicitly pinned (no `alg: none` confusion) | `jwt.decode(..., algorithms=[settings.jwt_algorithm])` | `test_auth.py` |
| Access + refresh token types can't be swapped | `payload["type"]` checked on every decode | `test_auth.py` |
| A user can never access another user's meeting | `MeetingService.get_owned_meeting` (404 if missing, 403 if not owned) | `test_meetings.py` |
| A user can never get semantic-search results from another user's meetings | `FaissIndexManager.search_within_ids` restricts the FAISS search itself via `IDSelectorBatch`, not a post-hoc filter | `test_embedding_and_search.py` |
| File upload: extension allow-list | `app/core/file_validation.py` | `test_meetings.py` |
| File upload: content (magic-byte) validation, not just extension/declared MIME type | `app/core/file_validation.py::_matches_known_signature` | `test_meetings.py` |
| File upload: size limit | `app/core/file_validation.py` | `test_meetings.py` |
| Unguessable S3 object keys (not client-controlled filenames) | `S3Storage.build_object_key` (UUID-based) | — |
| SQL injection | 100% SQLAlchemy ORM/`select()` constructs; zero raw string-interpolated SQL anywhere in `app/` | — |
| CORS is an explicit allow-list, not a wildcard | `settings.cors_origins_list` in `app/main.py` | — |
| Unhandled exceptions never leak stack traces / internal details to clients | `app/core/exceptions.py` + `FastAPI(debug=False)` hardcoded regardless of log-verbosity `DEBUG` setting (see inline comment in `app/main.py` for why this was a real bug we found and fixed) | `test_meetings.py::test_unhandled_exception_never_leaks_a_traceback_to_the_client` |
| AI output is validated before storage, never blindly saved | Every Gemini call goes through `generate_structured()` with a Pydantic `response_schema`; malformed/unparseable output raises `AIGenerationError` instead of being stored | `test_ai_services.py` |
| AI hallucination boundary (assignee/deadline/etc. null when not stated) | Prompted explicitly + code-level normalization (`none_if_blank`) in case the model returns `""` instead of `null` despite the prompt | `test_ai_services.py` |
| Secrets never in frontend env | Only `NEXT_PUBLIC_*` vars are frontend-visible; `BACKEND_API_URL` and all backend secrets stay server-only (`lib/backend-fetch.ts` imports `"server-only"`) | — |
| JWT never touches browser JS | Access/refresh tokens are stored in `httpOnly` cookies set by Next.js route handlers, never in `localStorage`/`sessionStorage`/readable client state | — |

## Requires infrastructure configuration (not verifiable from code)

These are real requirements from `Rules.md` that depend on how the app is actually
deployed, not on application code:

- **S3 bucket policy**: the bucket must deny public access (block public ACLs/policies at
  the bucket level). The app never generates public URLs -- only short-lived presigned
  URLs (`S3Storage.generate_presigned_download_url`, 1 hour expiry) -- but that only
  protects users if the bucket itself isn't separately made public.
- **IAM least privilege**: the IAM user/role the backend authenticates as should be
  scoped to `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` on this bucket's prefix
  only -- not broad S3 access, and not other AWS services.
- **Database credentials**: Neon's connection string should use a role scoped to this
  app's database, not an account-wide admin role.
- **Production `.env` handling**: `backend/.env` must never be committed (enforced by
  `.gitignore`) and should be injected via your platform's secret manager in production,
  not baked into the Docker image.
- **HTTPS termination**: cookies are set with `secure: true` when `NODE_ENV=production`
  (see `lib/auth-cookies.ts`) -- this only actually protects the cookie if the production
  deployment terminates TLS in front of the app; verify your reverse proxy /load balancer
  does this.

## Known accepted limitations (MVP scope, not oversights)

- **No refresh-token revocation/rotation**: `/auth/refresh` validates and reissues an
  access token but doesn't rotate or track refresh tokens server-side. If a refresh token
  is compromised, it remains valid until it expires (7 days) — there's no way to revoke
  it early. Fixing this needs a persisted refresh-token table (`Rules.md` -> "Avoid
  premature complexity" argues against adding this before it's a real requirement, but
  it's worth knowing about explicitly rather than by accident).
- **No rate limiting** on auth endpoints (login/register) or the AI-triggering upload
  endpoint. `Rules.md` doesn't call this out explicitly, but it's a common real-world
  gap worth flagging: brute-forcing login or spamming uploads (and therefore Gemini API
  spend) isn't currently throttled at the application layer.
