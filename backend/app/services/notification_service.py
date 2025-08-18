"""
Notification service — manages user notifications with support for in-app and email delivery.
"""
import uuid
import structlog
from typing import Any
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notification import Notification, NotificationType

logger = structlog.get_logger(__name__)

class NotificationService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: uuid.UUID, notification_type: NotificationType, title: str, message: str, data: dict[str, Any] | None = None) -> Notification:
        notif = Notification(user_id=user_id, type=notification_type, title=title, message=message, data=data or {})
        self.session.add(notif)
        await self.session.flush()
        await self.session.refresh(notif)
        logger.info("notification_created", user_id=str(user_id), type=notification_type.value)
        return notif

    async def get_user_notifications(self, user_id: uuid.UUID, unread_only: bool = False, offset: int = 0, limit: int = 20) -> list[Notification]:
        stmt = select(Notification).where(Notification.user_id == user_id).order_by(Notification.created_at.desc()).offset(offset).limit(limit)
        if unread_only:
            stmt = stmt.where(Notification.is_read == False)  # noqa: E712
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def mark_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        notif = await self.session.get(Notification, notification_id)
        if notif and notif.user_id == user_id:
            notif.is_read = True
            await self.session.flush()
            return True
        return False

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        stmt = update(Notification).where(Notification.user_id == user_id, Notification.is_read == False).values(is_read=True)  # noqa: E712
        result = await self.session.execute(stmt)
        return result.rowcount

    async def unread_count(self, user_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.is_read == False)  # noqa: E712
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def notify_match(self, candidate_id: uuid.UUID, job_id: uuid.UUID, score: float) -> None:
        await self.create(candidate_id, NotificationType.MATCH, "New Match!", f"You matched with a job with a score of {score:.0f}%", {"job_id": str(job_id), "score": score})

    async def notify_application_status(self, candidate_id: uuid.UUID, job_title: str, status: str) -> None:
        await self.create(candidate_id, NotificationType.APPLICATION_UPDATE, "Application Update", f"Your application for {job_title} has been {status}", {"status": status})
