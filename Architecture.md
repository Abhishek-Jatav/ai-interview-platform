# AI Meeting Intelligence Platform

# Architecture Document

## 1. Architecture Philosophy

The application will use a clean separation between frontend and backend.

```text
Frontend
    ↓
Secure Proxy
    ↓
Backend API
    ↓
Services
    ↓
Database / Redis / S3 / AI
```

The frontend must never directly communicate with:

* PostgreSQL
* Redis
* AWS S3 using secret credentials
* Gemini API
* Celery
* Internal AI services

All sensitive operations must go through the backend.

---

# 2. High-Level Architecture

```text
                     ┌──────────────────┐
                     │      User        │
                     └────────┬─────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │    Next.js       │
                     │    Frontend      │
                     └────────┬─────────┘
                              │
                         Secure Proxy
                              │
                              ▼
                     ┌──────────────────┐
                     │     FastAPI      │
                     │     Backend      │
                     └───────┬──────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
   PostgreSQL             Redis             AWS S3
      Neon                  │
                            ▼
                          Celery
                            │
                            ▼
                     AI Processing
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
         Whisper         Gemini       Embeddings
                                          │
                                          ▼
                                         FAISS
```

---

# 3. Frontend Architecture

Technology:

```text
Next.js
React
TypeScript
Tailwind CSS
```

Responsibilities:

* UI
* User interaction
* Client-side state
* Form validation
* Authentication state
* API communication
* Toast notifications
* Loading/error states
* Theme switching

Frontend must NOT contain business logic belonging to the backend.

---

# 4. Backend Architecture

Technology:

```text
FastAPI
SQLAlchemy
PostgreSQL
Celery
Redis
```

Backend responsibilities:

* Authentication
* Authorization
* Validation
* Meeting CRUD
* File upload handling
* S3 integration
* AI orchestration
* Database operations
* Background jobs
* Search
* Analytics

---

# 5. Backend Layering

Use:

```text
Router
   ↓
Service
   ↓
Repository
   ↓
Database
```

Example:

```text
meeting_router.py
       ↓
meeting_service.py
       ↓
meeting_repository.py
       ↓
PostgreSQL
```

Routers should remain thin.

Business logic should not be placed directly inside route handlers.

---

# 6. AI Processing Architecture

AI processing should be modular.

```text
Meeting
   ↓
Audio Extraction
   ↓
Faster-Whisper
   ↓
Transcript
   ↓
Gemini
   ├── Summary
   ├── Action Items
   └── Decisions
   ↓
Sentence Transformers
   ↓
Embeddings
   ↓
FAISS
```

Each AI operation should have its own service.

Example:

```text
transcription_service.py
summary_service.py
action_item_service.py
decision_service.py
embedding_service.py
search_service.py
```

---

# 7. Background Processing

Long-running operations must not block FastAPI requests.

Use:

```text
FastAPI
   ↓
Celery
   ↓
Redis
   ↓
Worker
```

Example:

```text
POST /meetings/upload
        ↓
Create meeting
        ↓
Queue Celery task
        ↓
Return response
        ↓
Celery Worker
        ↓
Process meeting
```

---

# 8. Folder Structure

The repository MUST follow this structure:

```text
AI-Meeting-Intelligence/
│
├── frontend/
│
│   ├── app/
│   │   ├── (auth)/
│   │   ├── dashboard/
│   │   ├── meetings/
│   │   ├── analytics/
│   │   ├── search/
│   │   ├── layout.tsx
│   │   └── page.tsx
│   │
│   ├── components/
│   │   ├── ui/
│   │   ├── auth/
│   │   ├── meetings/
│   │   ├── dashboard/
│   │   ├── analytics/
│   │   └── shared/
│   │
│   ├── context/
│   │   ├── AuthContext.tsx
│   │   └── ThemeContext.tsx
│   │
│   ├── hooks/
│   ├── lib/
│   ├── services/
│   ├── types/
│   ├── utils/
│   ├── public/
│   ├── .env.local
│   ├── .env.example
│   └── package.json
│
├── backend/
│
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │
│   │   ├── core/
│   │   │
│   │   ├── models/
│   │   │
│   │   ├── schemas/
│   │   │
│   │   ├── services/
│   │   │
│   │   ├── repositories/
│   │   │
│   │   ├── workers/
│   │   │
│   │   ├── ai/
│   │   │
│   │   ├── storage/
│   │   │
│   │   ├── database/
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   ├── .env
│   ├── .env.example
│   ├── requirements.txt
│   └── Dockerfile
│
├── PRD.md
├── Architecture.md
├── Rules.md
├── Phases.md
├── Design.md
├── CodingStandards.md
└── README.md
```

---

# 9. Environment Files

Frontend and backend must have separate environment files.

Frontend:

```text
frontend/.env.local
frontend/.env.example
```

Backend:

```text
backend/.env
backend/.env.example
```

Only frontend-safe variables may use:

```text
NEXT_PUBLIC_
```

Secrets must remain in the backend.

---

# 10. Frontend API Communication

Preferred flow:

```text
Browser
   ↓
Next.js API Proxy
   ↓
FastAPI
```

The browser should not directly expose the internal backend URL when avoidable.

Sensitive API operations should be proxied through Next.js.

---

# 11. Authentication Flow

```text
Register
   ↓
FastAPI
   ↓
Hash Password
   ↓
PostgreSQL

Login
   ↓
FastAPI
   ↓
Validate Credentials
   ↓
JWT
   ↓
Secure Cookie
```

Authentication state should be handled centrally using React Context.

---

# 12. Global Frontend State

Use Context API for global state where appropriate.

Initial contexts:

```text
AuthContext
ThemeContext
```

Do not create a Context for every component.

Local component state should remain local.

---

# 13. Toast Notifications

User-facing operations should provide feedback.

Examples:

```text
Meeting uploaded successfully
Meeting deleted successfully
Login successful
Invalid credentials
Processing started
Processing failed
Search failed
Profile updated
```

Toast notifications should be centralized and reusable.

---

# 14. Theme

The frontend must support:

```text
Light Mode
Dark Mode
```

A theme change button should be available in the application UI.

Theme logic must be reusable and centralized.

---

# 15. API Design

Use REST APIs.

Example:

```text
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/logout

GET    /api/v1/meetings
POST   /api/v1/meetings
GET    /api/v1/meetings/{id}
DELETE /api/v1/meetings/{id}

GET    /api/v1/search
GET    /api/v1/analytics
```

API versioning should start with:

```text
/api/v1
```

---

# 16. Error Flow

```text
Backend Exception
      ↓
Exception Handler
      ↓
Standard API Error
      ↓
Frontend API Layer
      ↓
Toast / UI Error
```

Errors must have predictable structures.

---

# 17. Deployment Architecture

MVP:

```text
AWS EC2
│
├── Frontend Container
├── Backend Container
└── Worker Container
```

External services:

```text
Neon PostgreSQL
AWS S3
Redis
```

Docker Compose can be used for local development.

GitHub Actions will handle CI/CD.

---

# 18. Architecture Principles

1. Separation of concerns
2. Reusable components
3. Small files
4. Modular services
5. Secure backend
6. Centralized error handling
7. Centralized authentication
8. Background processing for heavy tasks
9. No unnecessary abstraction
10. No premature microservices
