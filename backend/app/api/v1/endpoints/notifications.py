"""Notification endpoints."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db
from app.models.user import User
from app.schemas.common import SuccessResponse
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("/", summary="Get my notifications")
async def get_notifications(unread_only: bool = Query(False), page: int = 1, page_size: int = 20, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = NotificationService(session)
    notifs = await service.get_user_notifications(current_user.id, unread_only, (page - 1) * page_size, page_size)
    return [{"id": str(n.id), "type": n.type.value, "title": n.title, "message": n.message, "is_read": n.is_read, "data": n.data, "created_at": n.created_at.isoformat()} for n in notifs]

@router.get("/unread-count", summary="Get unread notification count")
async def get_unread_count(current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = NotificationService(session)
    count = await service.unread_count(current_user.id)
    return {"unread_count": count}

@router.post("/{notification_id}/read", response_model=SuccessResponse, summary="Mark notification as read")
async def mark_read(notification_id: uuid.UUID, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = NotificationService(session)
    await service.mark_read(notification_id, current_user.id)
    return SuccessResponse(message="Notification marked as read")

@router.post("/read-all", response_model=SuccessResponse, summary="Mark all notifications as read")
async def mark_all_read(current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = NotificationService(session)
    count = await service.mark_all_read(current_user.id)
    return SuccessResponse(message=f"{count} notifications marked as read")
