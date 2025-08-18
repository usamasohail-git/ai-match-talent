"""Company, Job, and Candidate repositories."""
import uuid
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.repositories.base import BaseRepository
from app.models.company import Company
from app.models.job import Job, JobStatus
from app.models.candidate import CandidateProfile
from app.models.matching import Application, Match

class CompanyRepository(BaseRepository[Company]):
    def __init__(self, session: AsyncSession):
        super().__init__(Company, session)
    async def get_by_slug(self, slug: str) -> Company | None:
        result = await self.session.execute(select(Company).where(Company.slug == slug))
        return result.scalar_one_or_none()

class JobRepository(BaseRepository[Job]):
    def __init__(self, session: AsyncSession):
        super().__init__(Job, session)
    async def get_active(self, offset: int = 0, limit: int = 20) -> list[Job]:
        result = await self.session.execute(select(Job).where(Job.status == JobStatus.ACTIVE).order_by(Job.created_at.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
    async def get_by_company(self, company_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[Job]:
        result = await self.session.execute(select(Job).where(Job.company_id == company_id).order_by(Job.created_at.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
    async def get_by_slug(self, slug: str) -> Job | None:
        result = await self.session.execute(select(Job).where(Job.slug == slug))
        return result.scalar_one_or_none()
    async def count_active(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(Job).where(Job.status == JobStatus.ACTIVE))
        return result.scalar_one()

class CandidateProfileRepository(BaseRepository[CandidateProfile]):
    def __init__(self, session: AsyncSession):
        super().__init__(CandidateProfile, session)
    async def get_by_user_id(self, user_id: uuid.UUID) -> CandidateProfile | None:
        result = await self.session.execute(select(CandidateProfile).where(CandidateProfile.user_id == user_id))
        return result.scalar_one_or_none()
    async def get_open_candidates(self, offset: int = 0, limit: int = 20) -> list[CandidateProfile]:
        result = await self.session.execute(select(CandidateProfile).where(CandidateProfile.is_open_to_work == True).offset(offset).limit(limit))  # noqa: E712
        return list(result.scalars().all())

class ApplicationRepository(BaseRepository[Application]):
    def __init__(self, session: AsyncSession):
        super().__init__(Application, session)
    async def get_by_candidate(self, candidate_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[Application]:
        result = await self.session.execute(select(Application).where(Application.candidate_id == candidate_id).order_by(Application.applied_at.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
    async def get_by_job(self, job_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[Application]:
        result = await self.session.execute(select(Application).where(Application.job_id == job_id).order_by(Application.applied_at.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
    async def exists(self, candidate_id: uuid.UUID, job_id: uuid.UUID) -> bool:
        result = await self.session.execute(select(Application).where(Application.candidate_id == candidate_id, Application.job_id == job_id))
        return result.scalar_one_or_none() is not None

class MatchRepository(BaseRepository[Match]):
    def __init__(self, session: AsyncSession):
        super().__init__(Match, session)
    async def get_candidate_matches(self, candidate_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[Match]:
        result = await self.session.execute(select(Match).where(Match.candidate_id == candidate_id).order_by(Match.overall_score.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
    async def get_job_matches(self, job_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[Match]:
        result = await self.session.execute(select(Match).where(Match.job_id == job_id).order_by(Match.overall_score.desc()).offset(offset).limit(limit))
        return list(result.scalars().all())
