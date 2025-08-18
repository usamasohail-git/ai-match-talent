"""Job listing CRUD endpoints."""
import re
import uuid
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db, require_recruiter
from app.core.exceptions import NotFoundException
from app.db.repositories.domain_repositories import JobRepository
from app.models.user import User
from app.schemas.job import JobCreate, JobUpdate, JobResponse, JobListResponse
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.get("/", response_model=list[JobListResponse], summary="List active jobs")
async def list_jobs(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    jobs = await repo.get_active(offset=(page - 1) * page_size, limit=page_size)
    return [JobListResponse.model_validate(j) for j in jobs]

@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED, summary="Create a job listing")
async def create_job(data: JobCreate, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    slug = re.sub(r"[^a-z0-9]+", "-", data.title.lower()).strip("-")
    job_data = data.model_dump()
    job_data["slug"] = slug
    job_data["posted_by"] = current_user.id
    job_data["status"] = "active"
    job = await repo.create(job_data)
    return JobResponse.model_validate(job)

@router.get("/{job_id}", response_model=JobResponse, summary="Get job details")
async def get_job(job_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    job = await repo.get_by_id(job_id)
    if not job:
        raise NotFoundException("Job", str(job_id))
    return JobResponse.model_validate(job)

@router.put("/{job_id}", response_model=JobResponse, summary="Update a job listing")
async def update_job(job_id: uuid.UUID, data: JobUpdate, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    job = await repo.update(job_id, data.model_dump(exclude_unset=True))
    if not job:
        raise NotFoundException("Job", str(job_id))
    return JobResponse.model_validate(job)

@router.delete("/{job_id}", response_model=SuccessResponse, summary="Delete a job listing")
async def delete_job(job_id: uuid.UUID, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    deleted = await repo.delete(job_id)
    if not deleted:
        raise NotFoundException("Job", str(job_id))
    return SuccessResponse(message="Job deleted")

@router.get("/company/{company_id}", response_model=list[JobListResponse], summary="List jobs by company")
async def list_jobs_by_company(company_id: uuid.UUID, page: int = 1, page_size: int = 20, session: AsyncSession = Depends(get_db)):
    repo = JobRepository(session)
    jobs = await repo.get_by_company(company_id, offset=(page - 1) * page_size, limit=page_size)
    return [JobListResponse.model_validate(j) for j in jobs]
