# AI Meeting Intelligence Platform

# Product Requirements Document (PRD)

## 1. Project Overview

AI Meeting Intelligence Platform is an AI-powered application that converts recorded meetings into structured, searchable, and actionable information.

Users can upload meeting audio/video files. The platform processes the meeting using AI and provides:

* Transcription
* AI-generated summary
* Action items
* Key decisions
* Semantic search
* Meeting history
* Analytics

The goal is to reduce the time users spend manually reviewing meetings and help teams quickly understand what was discussed, decided, and assigned.

---

# 2. Problem Statement

Teams spend significant time:

* Reviewing long meeting recordings
* Writing meeting notes
* Identifying action items
* Finding important decisions
* Searching previous meetings
* Tracking meeting activity

Traditional meeting recordings are difficult to search and consume.

The platform solves this by automatically converting unstructured meeting recordings into structured knowledge.

---

# 3. Target Users

## 3.1 Startups

Startups can use the platform to:

* Record and upload team meetings
* Generate meeting notes
* Track decisions
* Track assigned tasks
* Search previous discussions

## 3.2 HR Teams

HR teams can use the platform for:

* Interview recordings
* Internal meetings
* Candidate discussions
* Performance discussions
* Meeting documentation

## 3.3 Sales Teams

Sales teams can use the platform to:

* Analyze customer meetings
* Extract customer requirements
* Identify action items
* Identify decisions
* Search previous customer discussions

---

# 4. Product Goals

The MVP should:

1. Allow users to securely authenticate.
2. Allow users to upload meeting recordings.
3. Process recordings asynchronously.
4. Generate accurate transcripts.
5. Generate useful AI summaries.
6. Extract action items.
7. Extract key decisions.
8. Make meetings searchable using semantic search.
9. Maintain meeting history.
10. Provide basic analytics.

---

# 5. MVP Features

## 5.1 Authentication

Users can:

* Register
* Login
* Logout
* Access protected resources
* Refresh authentication where required

Authentication will use JWT.

---

## 5.2 User Management

Users should have:

* ID
* Name
* Email
* Password hash
* Created timestamp
* Updated timestamp

Future versions may introduce organizations and teams.

---

## 5.3 Meeting Upload

Users can upload:

* Audio files
* Video files

The backend should validate:

* File type
* File size
* Authentication
* Ownership

Files should be stored in AWS S3.

The application should not permanently store large meeting files inside the application server.

---

# 6. Meeting Processing

Meeting processing should happen asynchronously.

Flow:

```text
Upload
   ↓
Store file
   ↓
Create Meeting
   ↓
Queue background job
   ↓
Extract audio
   ↓
Transcription
   ↓
AI analysis
   ↓
Generate embeddings
   ↓
Store vector data
   ↓
Mark processing complete
```

Users should not need to keep the browser open while processing occurs.

---

# 7. AI Transcription

Technology:

```text
Faster-Whisper
```

The system should generate:

* Full transcript
* Timestamp information where available
* Speaker information if implemented
* Processing status

Possible statuses:

```text
UPLOADED
PROCESSING
COMPLETED
FAILED
```

---

# 8. AI Meeting Summary

The AI should generate a structured summary containing:

* Meeting overview
* Main topics
* Important discussion points
* Conclusions
* Key takeaways

The summary should be concise and useful rather than simply repeating the transcript.

---

# 9. Action Items

The system should identify tasks discussed during the meeting.

Each action item should contain, where available:

* Task
* Assignee
* Deadline
* Context
* Confidence

Example:

```text
Task:
Send updated pricing document

Assignee:
Rahul

Deadline:
Friday

Context:
Customer requested revised pricing.
```

The AI must not invent missing information.

If an assignee or deadline is not explicitly mentioned:

```text
assignee: null
deadline: null
```

---

# 10. Key Decisions

The system should identify important decisions made during the meeting.

Each decision should contain:

* Decision
* Context
* Supporting discussion
* Timestamp if available

The system must distinguish between:

```text
Discussion
```

and

```text
Decision
```

A proposal should not automatically be treated as a final decision.

---

# 11. Semantic Search

Users should be able to search their meetings using natural language.

Example:

```text
"What did we decide about the pricing strategy?"
```

The system should search meeting embeddings and return relevant meetings/transcript sections.

Technology:

```text
Sentence Transformers
FAISS
```

Search should return:

* Meeting
* Relevant transcript section
* Similarity score
* Timestamp where available

---

# 12. Meeting History

Users should be able to view previous meetings.

Meeting list should contain:

* Meeting title
* Date
* Duration
* Processing status
* File type
* Created timestamp

Users should be able to open a meeting to view its details.

---

# 13. Meeting Details

Meeting details should contain:

```text
Meeting Information
Transcript
Summary
Action Items
Key Decisions
Searchable Content
Processing Status
```

---

# 14. Analytics Dashboard

MVP analytics:

* Total meetings
* Completed meetings
* Processing meetings
* Failed meetings
* Total meeting duration
* Search usage
* User activity

Analytics should initially use PostgreSQL/SQL queries.

A separate analytics infrastructure is not required for MVP.

---

# 15. Non-Functional Requirements

## Security

The system must:

* Hash passwords
* Validate JWTs
* Protect APIs
* Validate uploaded files
* Validate ownership
* Prevent unauthorized meeting access
* Never expose secret keys to frontend
* Never expose AWS credentials
* Never expose database credentials

---

## Performance

The frontend should remain responsive while meetings are processing.

Long-running operations must use background workers.

---

## Reliability

If AI processing fails:

```text
FAILED
```

must be stored as the meeting status.

The user should receive a clear error notification.

---

# 16. MVP Boundaries

The MVP will NOT initially include:

* Live meeting recording
* Real-time transcription
* Real-time meeting assistant
* Calendar integrations
* Slack integration
* Microsoft Teams integration
* Zoom integration
* Advanced speaker diarization
* Advanced recommendation systems
* Multi-region infrastructure
* Kubernetes
* Microservices

These may be considered in future versions.

---

# 17. Success Criteria

The MVP is successful when an authenticated user can:

```text
Register
   ↓
Login
   ↓
Upload meeting
   ↓
Wait for processing
   ↓
View transcript
   ↓
View summary
   ↓
View action items
   ↓
View decisions
   ↓
Search meeting knowledge
   ↓
View analytics
```

---

# 18. Tech Stack

Frontend:

* Next.js
* React
* TypeScript
* Tailwind CSS

Backend:

* FastAPI
* Python
* SQLAlchemy

Database:

* Neon PostgreSQL

Authentication:

* JWT

AI:

* Gemini 2.5 Flash

Speech-to-Text:

* Faster-Whisper

Embeddings:

* Sentence Transformers

Vector Search:

* FAISS

Background Processing:

* Celery
* Redis

Storage:

* AWS S3

Deployment:

* Docker
* AWS EC2

Version Control:

* Git
* GitHub
