"""
User repository with authentication-specific queries.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.base import BaseRepository
from app.models.user import User, UserRole


class UserRepository(BaseRepository[User]):
    """Repository for User model with auth-specific methods."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> User | None:
        """Find a user by email address."""
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_active_by_id(self, user_id: uuid.UUID) -> User | None:
        """Get an active user by ID."""
        query = select(User).where(
            User.id == user_id,
            User.is_active == True,  # noqa: E712
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_role(
        self,
        role: UserRole,
        offset: int = 0,
        limit: int = 20,
    ) -> list[User]:
        """Get users by role."""
        query = (
            select(User)
            .where(User.role == role)
            .offset(offset)
            .limit(limit)
            .order_by(User.created_at.desc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def email_exists(self, email: str) -> bool:
        """Check if an email is already registered."""
        user = await self.get_by_email(email)
        return user is not None

    async def update_last_login(self, user_id: uuid.UUID) -> None:
        """Update the last_login timestamp."""
        from datetime import datetime, timezone

        user = await self.get_by_id(user_id)
        if user:
            user.last_login = datetime.now(timezone.utc)
            await self.session.flush()

    async def deactivate(self, user_id: uuid.UUID) -> bool:
        """Deactivate a user account."""
        user = await self.get_by_id(user_id)
        if user is None:
            return False
        user.is_active = False
        await self.session.flush()
        return True

    async def count_by_role(self, role: UserRole) -> int:
        """Count users by role."""
        from sqlalchemy import func

        query = select(func.count()).select_from(User).where(User.role == role)
        result = await self.session.execute(query)
        return result.scalar_one()
