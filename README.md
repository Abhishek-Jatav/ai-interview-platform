
# AI Meeting Intelligence Platform

A full-stack app that turns recorded meetings (audio or video) into transcripts, summaries, action items and key decisions that you can search.

## Features

- User registration and login (JWT)
- Upload audio or video recordings (mp3, wav, m4a, mp4, mov, webm)
- Speech-to-text using Faster-Whisper
- AI summaries, action items and key decisions using Gemini
- Semantic search (search by meaning, not just exact words)
- Meeting history and analytics
- Background processing, so uploads don't block the app

## How It Works

1. You upload a recording.
2. The file is saved in AWS S3.
3. A background worker converts the speech to text.
4. Gemini creates the summary, action items and decisions.
5. The text is indexed with FAISS so you can search it.

## Tech Stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS
- Backend: FastAPI, Python, SQLAlchemy
- Database: PostgreSQL (local with Docker, Neon in production)
- Background jobs: Celery and Redis
- AI: Gemini 2.5 Flash, Faster-Whisper, Sentence Transformers, FAISS
- File storage: AWS S3

## Run Locally

You need Docker Desktop, a Gemini API key and an AWS S3 bucket.

1. Clone the project:

```bash
git clone https://github.com/Abhishek-Jatav/ai-interview-platform.git
cd ai-interview-platform
```

2. Create the settings file:

```bash
cp backend/.env.example backend/.env
```

3. In `backend/.env`, fill in `JWT_SECRET`, `GEMINI_API_KEY` and the four `AWS_` values.
4. Start everything:

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs

The database and Redis start automatically, and database tables are created for you.

## Main API Routes

All routes start with `/api/v1`.

- `POST /auth/register` and `POST /auth/login`: create an account and sign in
- `POST /meetings`: upload a recording
- `GET /meetings`: list your meetings
- `GET /meetings/{id}/detail`: transcript, summary, action items and decisions
- `DELETE /meetings/{id}`: delete a meeting
- `GET /search`: search your meetings
- `GET /analytics`: view statistics
- `GET /health`: check that the server is running

## Project Structure

```text
ai-interview-platform/
  backend/             FastAPI app, AI services, worker, tests
  frontend/            Next.js app
  docker-compose.yml   Local setup
  render.yaml          Backend deployment settings
```

## More Documentation

- [Product requirements](./PRD.md)
- [Architecture](./Architecture.md)
- [Security](./SECURITY.md)
- [Deployment (Render and Netlify)](./DEPLOYMENT.md)

## Security

Keep all secret keys in `.env` files and never commit them to GitHub.

## Author

Abhishek
