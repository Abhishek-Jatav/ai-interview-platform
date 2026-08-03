# AI Meeting Intelligence Platform

# Rules

This document defines the technical rules and boundaries of the project.

These rules must be followed whenever new code is added.

---

# 1. Core Rules

## Rule 1 — Reusable Code

Prefer reusable:

* Components
* Hooks
* Services
* Utilities
* Validators
* API clients
* AI modules

Do not duplicate the same logic across multiple files.

---

## Rule 2 — Small Files

Do NOT create giant files.

Avoid:

```text
MeetingPage.tsx
```

containing:

* UI
* API calls
* validation
* state management
* business logic
* formatting
* error handling

Instead:

```text
MeetingPage.tsx
MeetingHeader.tsx
MeetingSummary.tsx
MeetingActions.tsx
meeting.service.ts
meeting.types.ts
```

---

# 2. Frontend Rules

Use:

```text
Next.js
React
TypeScript
Tailwind CSS
```

Do not introduce another frontend framework.

---

## Component Rules

Components should have one primary responsibility.

Good:

```text
MeetingCard
MeetingList
MeetingSummary
ActionItemCard
```

Avoid:

```text
EverythingComponent
```

---

# 3. Context API

Use Context API for global application state.

Allowed initial contexts:

```text
AuthContext
ThemeContext
```

Do not use Context for temporary component state.

Example:

```text
Modal open/close
Input value
Dropdown state
```

These should remain local.

---

# 4. Toast Notifications

Important user actions should provide immediate feedback.

Use toast notifications for:

* Success
* Error
* Warning
* Important status changes

Avoid unnecessary toast spam.

Example:

```text
Upload successful
Login successful
Meeting deleted
Processing failed
```

---

# 5. Loading States

Every asynchronous UI operation must have an appropriate loading state.

Examples:

```text
Loading...
Uploading...
Processing...
Searching...
Deleting...
```

Do not leave users wondering whether an operation is running.

---

# 6. Error Handling

Never silently ignore errors.

Bad:

```text
try {
   await upload()
} catch {}
```

Good:

```text
try {
   await upload()
} catch (error) {
   handleApiError(error)
}
```

Errors should be:

1. Logged appropriately
2. Converted to predictable API responses
3. Displayed to users when relevant

Never expose internal stack traces to users.

---

# 7. Backend Rules

Backend:

```text
FastAPI
SQLAlchemy
PostgreSQL
Celery
Redis
```

Backend routes must remain thin.

Bad:

```text
Route
 ├── validation
 ├── database queries
 ├── AI calls
 ├── S3 calls
 └── business logic
```

Good:

```text
Router
 ↓
Service
 ↓
Repository
```

---

# 8. Database Rules

Use SQLAlchemy.

Database access should be centralized.

Do not place raw database queries randomly inside route files.

Use:

```text
models/
repositories/
services/
```

Database migrations must be version controlled.

---

# 9. Authentication Rules

Passwords must never be stored as plain text.

JWT secrets must never be committed.

Authentication secrets must exist only in backend environment variables.

Never place:

```text
JWT_SECRET
DATABASE_URL
AWS_SECRET_ACCESS_KEY
GEMINI_API_KEY
```

inside frontend environment variables.

---

# 10. Backend Security

The backend must validate:

* Authentication
* Authorization
* Request body
* Query parameters
* File type
* File size
* Resource ownership

A user must never access another user's meeting simply by changing:

```text
/meetings/{id}
```

---

# 11. Proxy Rule

Frontend should communicate with the backend through a controlled API/proxy layer.

Do not expose unnecessary backend infrastructure directly to the browser.

Never expose:

```text
Database
Redis
Celery
AWS credentials
AI API keys
```

to the frontend.

---

# 12. Environment Rules

Use separate environment files.

```text
frontend/.env.local
backend/.env
```

Commit only:

```text
.env.example
```

Never commit:

```text
.env
.env.local
```

---

# 13. AI Rules

AI output must always be treated as untrusted/generated data.

Never assume AI output is correct.

---

# 14. AI Hallucination Boundary

The AI must NOT invent:

* Names
* Dates
* Deadlines
* Decisions
* Tasks
* Attendees
* Numbers
* Customer requirements

If information is unavailable:

```text
null
```

or:

```text
Not specified
```

must be used.

---

# 15. AI Structured Output

AI responses should use structured schemas.

Example:

```json
{
  "summary": "...",
  "action_items": [],
  "decisions": []
}
```

The backend must validate AI output before storing it.

Never blindly save raw AI output into the database.

---

# 16. AI Prompt Rules

Prompts should:

* Clearly define the task
* Provide the transcript
* Define expected output
* Define what the AI must not infer
* Require structured output
* Handle missing information

Prompts should be stored separately from business logic where practical.

---

# 17. AI Failure Handling

AI services can fail.

The system must handle:

```text
Timeout
Rate limit
Invalid response
Malformed JSON
Provider error
Model unavailable
```

A failed AI operation must not crash the entire application.

---

# 18. Background Job Rules

Use Celery for long-running tasks.

Examples:

```text
Transcription
AI analysis
Embedding generation
Large file processing
```

Never make a user wait on a long-running FastAPI request unnecessarily.

---

# 19. File Upload Rules

Uploaded files must be validated.

Check:

```text
File extension
MIME type
File size
Authentication
Ownership
```

Do not trust the filename supplied by the client.

Generate safe storage keys.

---

# 20. S3 Rules

Meeting files belong in AWS S3.

Do not store large files directly inside PostgreSQL.

Do not expose S3 credentials to the frontend.

Use controlled access to files.

---

# 21. Vector Search Rules

FAISS is used for semantic search.

Embeddings should be generated consistently using the same embedding model.

Search results must respect user ownership.

A user must never receive semantic-search results from another user's meetings.

---

# 22. Libraries Rule

Do not install a library simply because it is popular.

Before adding a dependency ask:

1. Is it necessary?
2. Does the existing stack already solve this?
3. Does it introduce unnecessary complexity?
4. Is it maintained?
5. Does it create security concerns?

Prefer established, minimal dependencies.

---

# 23. Avoid

Do not introduce in MVP:

```text
Microservices
Kubernetes
Kafka
RabbitMQ
GraphQL
Redux
MongoDB
Multiple databases
Complex event-driven architecture
```

unless a real requirement appears.

---

# 24. Product Boundary

Do not build features outside the PRD without explicitly updating the PRD.

The PRD is the source of truth for product scope.

---

# 25. Definition of Done

A feature is complete only when:

* Code works
* Error handling exists
* Loading state exists
* Authentication is checked where required
* Authorization is checked where required
* API is tested
* UI is responsive
* Toast feedback exists where appropriate
* No secrets are exposed
* Code follows project standards
