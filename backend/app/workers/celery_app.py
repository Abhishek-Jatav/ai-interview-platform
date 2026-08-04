"""
Celery application instance.

Run a worker with:
    celery -A app.workers.celery_app worker --loglevel=info

Rules.md -> Background Job Rules: long-running operations (transcription,
AI analysis, embeddings, large file processing) must go through Celery,
never block a FastAPI request.
"""

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "ai_meeting_intelligence",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    # Long AI jobs (whisper transcription, gemini calls) shouldn't be
    # silently killed; ack late + reject on lost worker keeps a job
    # retryable instead of vanishing if a worker crashes mid-task.
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)
