"""Admin endpoints — dashboard stats, user management, feature flags."""
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, require_admin
from app.models.user import User, UserRole
from app.models.job import Job, JobStatus
from app.db.repositories.user_repository import UserRepository
from app.db.repositories.domain_repositories import JobRepository
from app.schemas.auth import UserResponse
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/stats", summary="Get platform statistics", dependencies=[Depends(require_admin)])
async def get_stats(session: AsyncSession = Depends(get_db)):
    user_repo = UserRepository(session)
    job_repo = JobRepository(session)
    total_users = await user_repo.count()
    candidates = await user_repo.count_by_role(UserRole.CANDIDATE)
    recruiters = await user_repo.count_by_role(UserRole.RECRUITER)
    active_jobs = await job_repo.count_active()
    return {"total_users": total_users, "candidates": candidates, "recruiters": recruiters, "active_jobs": active_jobs}

@router.get("/users", response_model=list[UserResponse], summary="List all users", dependencies=[Depends(require_admin)])
async def list_users(page: int = 1, page_size: int = 50, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    users = await repo.get_all(offset=(page - 1) * page_size, limit=page_size, order_by="-created_at")
    return [UserResponse.model_validate(u) for u in users]

@router.post("/users/{user_id}/deactivate", response_model=SuccessResponse, summary="Deactivate a user", dependencies=[Depends(require_admin)])
async def deactivate_user(user_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    result = await repo.deactivate(user_id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("User", str(user_id))
    return SuccessResponse(message="User deactivated")
