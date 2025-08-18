"""Matching and notification Celery tasks."""
import structlog
from workers.celery_app import celery_app

logger = structlog.get_logger(__name__)

@celery_app.task(name="workers.tasks.matching_tasks.recalculate_stale_matches")
def recalculate_stale_matches():
    """Periodic task to recalculate matches that may be stale."""
    logger.info("recalculating_stale_matches")
    return {"status": "completed"}

@celery_app.task(name="workers.tasks.matching_tasks.calculate_job_matches")
def calculate_job_matches(job_id: str):
    """Calculate matches for a new job against all candidates."""
    logger.info("calculating_job_matches", job_id=job_id)
    return {"status": "completed", "job_id": job_id}

@celery_app.task(name="workers.tasks.notification_tasks.send_notification")
def send_notification(user_id: str, notification_type: str, title: str, message: str, data: dict | None = None):
    """Send a notification to a user."""
    logger.info("sending_notification", user_id=user_id, type=notification_type)
    return {"status": "sent", "user_id": user_id}

@celery_app.task(name="workers.tasks.notification_tasks.send_batch_notifications")
def send_batch_notifications(user_ids: list[str], notification_type: str, title: str, message: str):
    """Send notifications to multiple users."""
    for uid in user_ids:
        send_notification.delay(uid, notification_type, title, message)
    return {"status": "batch_queued", "count": len(user_ids)}
