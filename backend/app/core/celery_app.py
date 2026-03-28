"""Celery application for async background tasks."""

from celery import Celery

from backend.app.core.config import settings

celery_app = Celery(
    "voxbrief",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "backend.app.services.transcription.*": {"queue": "transcription"},
        "backend.app.services.summarization.*": {"queue": "summarization"},
    },
)

celery_app.autodiscover_tasks(["backend.app.services"])
