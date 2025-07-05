"""
Notification model.

Handles user notifications for match alerts, application updates,
and system messages.
"""

import enum
import uuid

from sqlalchemy import Boolean, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class NotificationType(str, enum.Enum):
    """Notification categories."""

    MATCH_FOUND = "match_found"
    APPLICATION_UPDATE = "application_update"
    APPLICATION_RECEIVED = "application_received"
    PROFILE_VIEW = "profile_view"
    JOB_RECOMMENDATION = "job_recommendation"
    CANDIDATE_RECOMMENDATION = "candidate_recommendation"
    RESUME_PROCESSED = "resume_processed"
    SYSTEM = "system"


class Notification(Base, UUIDMixin, TimestampMixin):
    """User notification with type-specific data payload."""

    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    read: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )
    data: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="Type-specific notification data",
    )
    action_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="notifications",
    )

    def __repr__(self) -> str:
        return f"<Notification(id={self.id}, type={self.type}, read={self.read})>"
