# AI Meeting Intelligence Platform

An AI-powered platform that turns recorded meetings (audio/video) into structured,
searchable, actionable information: transcripts, summaries, action items, key decisions,
semantic search, meeting history, and analytics.

## Documentation

Read these in order before writing code:

1. [`PRD.md`](./PRD.md) — product requirements, scope, and MVP boundaries.
2. [`Architecture.md`](./Architecture.md) — system architecture, folder structure, data flow.
3. [`Rules.md`](./Rules.md) — hard technical rules (security, AI boundaries, layering).
4. [`Design.md`](./Design.md) — visual/UX design system (draft, finalized in Phase 1).
5. [`CodingStandards.md`](./CodingStandards.md) — naming conventions and formatting.
6. [`Phases.md`](./Phases.md) — build order; **do not skip ahead**.
7. [`SECURITY.md`](./SECURITY.md) — Phase 21 security review: what's enforced in code vs. what needs infra configuration.
8. [`DEPLOYMENT.md`](./DEPLOYMENT.md) — deploy the backend to Render and the frontend to Netlify.

## Tech Stack

| Layer            | Technology                              |
|------------------|------------------------------------------|
| Frontend         | Next.js, React, TypeScript, Tailwind CSS |
| Backend          | FastAPI, Python, SQLAlchemy              |
| Database         | Neon PostgreSQL                          |
| Auth             | JWT                                      |
| AI               | Gemini 2.5 Flash                         |
| Speech-to-Text   | Faster-Whisper                           |
| Embeddings       | Sentence Transformers                    |
| Vector Search    | FAISS                                    |
| Background Jobs  | Celery + Redis                           |
| File Storage     | AWS S3                                   |
| Deployment       | Docker, AWS EC2                          |

## Project Structure

```text
AI-Meeting-Intelligence/
├── frontend/          # Next.js app
├── backend/           # FastAPI app
├── PRD.md
├── Architecture.md
├── Rules.md
├── Phases.md
├── Design.md
├── CodingStandards.md
└── README.md
```

See `Architecture.md` §8 for the full internal folder layout of `frontend/` and `backend/`.

## Current Status

Phase 0 (Project Foundation) is complete: repository skeleton, documentation, `.gitignore`,
and environment file examples are in place. Next up is Phase 1 (Product & Design), then
Phase 2 (Database).

## Local Development

### Option A: Docker Compose (recommended)

This spins up Postgres, Redis, the backend, a Celery worker, and the frontend together.

```bash
cp backend/.env.example backend/.env   # fill in GEMINI_API_KEY, AWS_* creds, etc.
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000/docs
- Migrations run automatically on backend/worker startup (see `backend/docker-entrypoint.sh`).

### Option B: Run natively (once Phase 3+/10+ scaffolding lands)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

Copy `backend/.env.example` → `backend/.env` and `frontend/.env.example` →
`frontend/.env.local`, then fill in real values. Never commit the real `.env` files.

## Security Notes

* Secrets (`JWT_SECRET`, `DATABASE_URL`, AWS credentials, `GEMINI_API_KEY`) live only in
  the backend environment — never in the frontend.
* All sensitive operations are proxied through the backend; the frontend never talks to
  Postgres, Redis, S3, or the AI provider directly.
