"""
Resume repository with resume-specific queries.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repositories.base import BaseRepository
from app.models.resume import Resume, ResumeStatus, ResumeVersion


class ResumeRepository(BaseRepository[Resume]):
    """Repository for Resume model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Resume, session)

    async def get_by_candidate(
        self,
        candidate_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Resume]:
        """Get all resumes for a candidate."""
        query = (
            select(Resume)
            .where(Resume.candidate_id == candidate_id)
            .order_by(Resume.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_primary(self, candidate_id: uuid.UUID) -> Resume | None:
        """Get the primary resume for a candidate."""
        query = select(Resume).where(
            Resume.candidate_id == candidate_id,
            Resume.is_primary == True,  # noqa: E712
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_status(
        self, resume_id: uuid.UUID, status: ResumeStatus
    ) -> Resume | None:
        """Update resume processing status."""
        resume = await self.get_by_id(resume_id)
        if resume is None:
            return None
        resume.status = status
        await self.session.flush()
        return resume


class ResumeVersionRepository(BaseRepository[ResumeVersion]):
    """Repository for ResumeVersion model."""

    def __init__(self, session: AsyncSession):
        super().__init__(ResumeVersion, session)

    async def get_versions(
        self, resume_id: uuid.UUID
    ) -> list[ResumeVersion]:
        """Get all versions of a resume ordered by version desc."""
        query = (
            select(ResumeVersion)
            .where(ResumeVersion.resume_id == resume_id)
            .order_by(ResumeVersion.version.desc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_latest_version(
        self, resume_id: uuid.UUID
    ) -> ResumeVersion | None:
        """Get the latest version of a resume."""
        query = (
            select(ResumeVersion)
            .where(ResumeVersion.resume_id == resume_id)
            .order_by(ResumeVersion.version.desc())
            .limit(1)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
