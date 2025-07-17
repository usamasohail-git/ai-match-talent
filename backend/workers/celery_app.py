"""
Celery application configuration.

Configures Celery with Redis as broker and result backend,
task routing, serialization, and retry policies.
"""

from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "ai_talent_match",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Celery configuration
celery_app.conf.update(
    # Serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,

    # Task execution
    task_track_started=True,
    task_time_limit=600,  # 10 minutes max per task
    task_soft_time_limit=540,  # Soft limit 9 minutes
    task_acks_late=True,
    worker_prefetch_multiplier=1,

    # Retry policy
    task_default_retry_delay=60,
    task_max_retries=3,

    # Result backend
    result_expires=86400,  # Results expire after 24 hours

    # Task routing
    task_routes={
        "workers.tasks.resume_tasks.*": {"queue": "resume_processing"},
        "workers.tasks.matching_tasks.*": {"queue": "matching"},
        "workers.tasks.notification_tasks.*": {"queue": "notifications"},
    },

    # Beat schedule for periodic tasks
    beat_schedule={
        "recalculate-stale-matches": {
            "task": "workers.tasks.matching_tasks.recalculate_stale_matches",
            "schedule": 3600.0,  # Every hour
        },
    },
)

# Auto-discover tasks
celery_app.autodiscover_tasks(["workers.tasks"])
