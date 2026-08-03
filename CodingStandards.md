# AI Meeting Intelligence Platform

# Coding Standards

This document defines concrete naming and formatting conventions. `Rules.md` defines
*what* is allowed architecturally; this document defines *how* it should look in code.

---

## 1. General

* Language: TypeScript on the frontend, Python (typed, with type hints) on the backend.
* No `any` in TypeScript unless absolutely unavoidable — prefer `unknown` + narrowing.
* Prefer explicit return types on exported functions.
* Keep functions small and single-purpose (mirrors `Rules.md` → Small Files).
* No commented-out dead code committed to the repository.
* No `print`/`console.log` left in committed code — use the logger.

---

## 2. Naming Conventions

### Frontend (Next.js / React / TypeScript)

```text
Components         PascalCase        MeetingCard.tsx
Hooks               camelCase, "use" useMeetingUpload.ts
Context             PascalCase        AuthContext.tsx
Services            camelCase.service.ts   meeting.service.ts
Types/Interfaces     PascalCase        MeetingResponse
Utils                camelCase.ts      formatDuration.ts
Folders               kebab-case        meeting-details/
```

### Backend (FastAPI / Python)

```text
Modules/files        snake_case        meeting_service.py
Classes              PascalCase        MeetingService
Functions/variables  snake_case        create_meeting()
Constants             UPPER_SNAKE_CASE  MAX_FILE_SIZE_MB
Pydantic Schemas     PascalCase + verb MeetingCreate, MeetingOut
SQLAlchemy Models    PascalCase        Meeting, ActionItem
```

---

## 3. File Organization

* One React component per file.
* One FastAPI router per resource (`meeting_router.py`, `auth_router.py`, …).
* Services contain business logic; repositories contain data access; routers stay thin
  (see `Architecture.md` → Backend Layering).
* AI logic lives under `backend/app/ai/`, one service per AI responsibility
  (`transcription_service.py`, `summary_service.py`, `action_item_service.py`,
  `decision_service.py`, `embedding_service.py`, `search_service.py`).

---

## 4. API Conventions

* All routes are versioned under `/api/v1`.
* Use plural nouns for resources: `/meetings`, `/meetings/{id}`.
* Use standard HTTP status codes (`201` for created, `204` for no-content deletes, `404`
  for not found, `403` for forbidden, `401` for unauthenticated, `422` for validation).
* All error responses follow one predictable shape, e.g.:

```json
{
  "error": {
    "code": "MEETING_NOT_FOUND",
    "message": "Meeting not found"
  }
}
```

---

## 5. Git Conventions

* Branch naming: `feature/<short-description>`, `fix/<short-description>`.
* Commit messages: imperative mood, short summary line.

```text
feat(auth): add JWT refresh endpoint
fix(upload): reject files over size limit
docs(readme): add local setup instructions
```

* Never commit `.env`, `.env.local`, credentials, or generated artifacts (`node_modules`,
  `__pycache__`, build output).

---

## 6. Testing Conventions

* Backend tests live under `backend/tests/`, mirroring the `app/` structure.
* Test file naming: `test_<module_name>.py`.
* Every new service/router should ship with at least a happy-path and a
  failure-path test.

---

## 7. Formatting & Linting

* Frontend: ESLint + Prettier (Next.js defaults), Tailwind class sorting plugin.
* Backend: `black` for formatting, `ruff` (or `flake8`) for linting, `mypy` optional for
  type checking.
* CI (Phase 19) should fail the build on lint errors.
