"""Matching and application endpoints."""
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db, require_candidate, require_recruiter
from app.core.exceptions import NotFoundException, AlreadyExistsException
from app.db.repositories.domain_repositories import ApplicationRepository, MatchRepository, JobRepository
from app.models.user import User
from app.models.matching import ApplicationStatus
from app.schemas.matching import ApplicationCreate, ApplicationUpdateStatus, ApplicationResponse, MatchResponse, MatchListResponse
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/matching", tags=["Matching"])

# ── Matches ──────────────────────────────────────────────────────
@router.get("/matches/me", response_model=list[MatchListResponse], summary="Get my matches")
async def get_my_matches(page: int = 1, page_size: int = 20, current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    repo = MatchRepository(session)
    matches = await repo.get_candidate_matches(current_user.id, offset=(page - 1) * page_size, limit=page_size)
    return [MatchListResponse.model_validate(m) for m in matches]

@router.get("/matches/job/{job_id}", response_model=list[MatchListResponse], summary="Get matches for a job")
async def get_job_matches(job_id: uuid.UUID, page: int = 1, page_size: int = 20, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = MatchRepository(session)
    matches = await repo.get_job_matches(job_id, offset=(page - 1) * page_size, limit=page_size)
    return [MatchListResponse.model_validate(m) for m in matches]

@router.get("/matches/{match_id}", response_model=MatchResponse, summary="Get match details with explainability")
async def get_match_detail(match_id: uuid.UUID, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    repo = MatchRepository(session)
    match = await repo.get_by_id(match_id)
    if not match:
        raise NotFoundException("Match", str(match_id))
    return MatchResponse.model_validate(match)

# ── Applications ─────────────────────────────────────────────────
@router.post("/apply", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED, summary="Apply to a job")
async def apply_to_job(data: ApplicationCreate, current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    app_repo = ApplicationRepository(session)
    if await app_repo.exists(current_user.id, data.job_id):
        raise AlreadyExistsException("Application", "job_id", str(data.job_id))
    job_repo = JobRepository(session)
    job = await job_repo.get_by_id(data.job_id)
    if not job:
        raise NotFoundException("Job", str(data.job_id))
    app_data = {"candidate_id": current_user.id, "job_id": data.job_id, "cover_letter": data.cover_letter, "resume_version_id": data.resume_version_id, "status": ApplicationStatus.APPLIED, "applied_at": datetime.now(timezone.utc)}
    application = await app_repo.create(app_data)
    return ApplicationResponse.model_validate(application)

@router.get("/applications/me", response_model=list[ApplicationResponse], summary="Get my applications")
async def get_my_applications(page: int = 1, page_size: int = 20, current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    repo = ApplicationRepository(session)
    apps = await repo.get_by_candidate(current_user.id, offset=(page - 1) * page_size, limit=page_size)
    return [ApplicationResponse.model_validate(a) for a in apps]

@router.get("/applications/job/{job_id}", response_model=list[ApplicationResponse], summary="Get applications for a job")
async def get_job_applications(job_id: uuid.UUID, page: int = 1, page_size: int = 20, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = ApplicationRepository(session)
    apps = await repo.get_by_job(job_id, offset=(page - 1) * page_size, limit=page_size)
    return [ApplicationResponse.model_validate(a) for a in apps]

@router.patch("/applications/{application_id}/status", response_model=ApplicationResponse, summary="Update application status")
async def update_application_status(application_id: uuid.UUID, data: ApplicationUpdateStatus, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = ApplicationRepository(session)
    app = await repo.get_by_id(application_id)
    if not app:
        raise NotFoundException("Application", str(application_id))
    app.status = data.status
    app.notes = data.notes
    app.reviewed_at = datetime.now(timezone.utc)
    await session.flush()
    await session.refresh(app)
    return ApplicationResponse.model_validate(app)
