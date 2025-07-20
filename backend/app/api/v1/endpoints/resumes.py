"""
Resume API endpoints.

Provides resume upload, listing, versioning, and management.
"""

import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db, require_candidate
from app.models.user import User
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.schemas.resume import (
    ResumeListResponse,
    ResumeResponse,
    ResumeUploadResponse,
    ResumeVersionResponse,
)
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post(
    "/upload",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a resume",
    description="Upload a PDF or DOCX resume file. Triggers async processing pipeline.",
)
async def upload_resume(
    file: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    title: str = Form(default=None, description="Optional resume title"),
    current_user: User = Depends(require_candidate),
    session: AsyncSession = Depends(get_db),
) -> ResumeUploadResponse:
    """Upload a resume and trigger processing pipeline."""
    service = ResumeService(session)

    # Read file content
    file_content = await file.read()

    result = await service.upload_resume(
        candidate_id=current_user.candidate_profile.id,
        file_content=file_content,
        file_name=file.filename or "resume",
        content_type=file.content_type or "application/octet-stream",
        title=title,
    )

    # Trigger async processing
    from workers.tasks.resume_tasks import process_resume
    process_resume.delay(str(result.id), str(result.id))

    return result


@router.get(
    "/",
    response_model=list[ResumeListResponse],
    summary="List my resumes",
    description="Get all resumes for the current candidate.",
)
async def list_resumes(
    current_user: User = Depends(require_candidate),
    session: AsyncSession = Depends(get_db),
) -> list[ResumeListResponse]:
    """List all resumes for the current candidate."""
    service = ResumeService(session)
    return await service.list_resumes(current_user.candidate_profile.id)


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
    summary="Get resume details",
    description="Get detailed information about a specific resume.",
)
async def get_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db),
) -> ResumeResponse:
    """Get resume details."""
    service = ResumeService(session)
    return await service.get_resume(resume_id)


@router.get(
    "/{resume_id}/versions/{version_id}",
    response_model=ResumeVersionResponse,
    summary="Get resume version",
    description="Get a specific version of a resume with extracted content.",
)
async def get_resume_version(
    resume_id: uuid.UUID,
    version_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db),
) -> ResumeVersionResponse:
    """Get a specific resume version."""
    service = ResumeService(session)
    return await service.get_version(version_id)


@router.post(
    "/{resume_id}/set-primary",
    response_model=ResumeResponse,
    summary="Set as primary resume",
    description="Set a specific resume as the primary resume for the candidate.",
)
async def set_primary_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(require_candidate),
    session: AsyncSession = Depends(get_db),
) -> ResumeResponse:
    """Set a resume as the primary resume."""
    service = ResumeService(session)
    return await service.set_primary(current_user.candidate_profile.id, resume_id)


@router.delete(
    "/{resume_id}",
    response_model=SuccessResponse,
    summary="Delete a resume",
    description="Delete a resume and all its versions.",
)
async def delete_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(require_candidate),
    session: AsyncSession = Depends(get_db),
) -> SuccessResponse:
    """Delete a resume."""
    service = ResumeService(session)
    await service.delete_resume(resume_id)
    return SuccessResponse(message="Resume deleted successfully")
