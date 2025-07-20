"""
Resume service handling upload, versioning, and processing orchestration.
"""

import io
import os
import uuid
from datetime import datetime, timezone

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import (
    FileProcessingException,
    NotFoundException,
    ValidationException,
)
from app.db.repositories.resume_repository import (
    ResumeRepository,
    ResumeVersionRepository,
)
from app.models.resume import Resume, ResumeStatus, ResumeVersion
from app.schemas.resume import (
    ResumeListResponse,
    ResumeResponse,
    ResumeUploadResponse,
    ResumeVersionResponse,
)
from app.services.storage_service import storage_service

logger = structlog.get_logger(__name__)
settings = get_settings()

# Allowed MIME types for resume uploads
ALLOWED_CONTENT_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
}


class ResumeService:
    """Service for resume upload, versioning, and management."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.resume_repo = ResumeRepository(session)
        self.version_repo = ResumeVersionRepository(session)

    async def upload_resume(
        self,
        candidate_id: uuid.UUID,
        file_content: bytes,
        file_name: str,
        content_type: str,
        title: str | None = None,
    ) -> ResumeUploadResponse:
        """Upload a new resume or create a new version.

        Args:
            candidate_id: ID of the candidate uploading.
            file_content: Raw file bytes.
            file_name: Original file name.
            content_type: MIME type.
            title: Optional resume title.

        Returns:
            ResumeUploadResponse with upload details.

        Raises:
            ValidationException: If file type or size is invalid.
        """
        # Validate file type
        self._validate_file(file_name, content_type, len(file_content))

        # Determine file extension
        extension = os.path.splitext(file_name)[1].lower()

        # Upload to S3
        file_key = await storage_service.upload_file(
            io.BytesIO(file_content),
            file_name,
            content_type,
            folder=f"resumes/{candidate_id}",
        )

        # Get presigned URL for access
        file_url = await storage_service.get_presigned_url(file_key)

        # Create resume record
        resume_data = {
            "candidate_id": candidate_id,
            "title": title or file_name,
            "status": ResumeStatus.UPLOADED,
            "is_primary": False,
        }
        resume = await self.resume_repo.create(resume_data)

        # Create version record
        version_data = {
            "resume_id": resume.id,
            "version": 1,
            "file_name": file_name,
            "file_url": file_key,  # Store the S3 key, not presigned URL
            "file_size": len(file_content),
            "file_type": extension,
        }
        version = await self.version_repo.create(version_data)

        # Update resume with current version
        resume.current_version_id = version.id
        await self.session.flush()

        # Set as primary if first resume
        existing = await self.resume_repo.get_by_candidate(candidate_id)
        if len(existing) == 1:
            resume.is_primary = True
            await self.session.flush()

        logger.info(
            "resume_uploaded",
            resume_id=str(resume.id),
            candidate_id=str(candidate_id),
            file_name=file_name,
        )

        return ResumeUploadResponse(
            id=resume.id,
            candidate_id=candidate_id,
            title=resume.title,
            status=resume.status,
            version_count=resume.version_count,
            is_primary=resume.is_primary,
            created_at=resume.created_at,
            updated_at=resume.updated_at,
        )

    async def get_resume(self, resume_id: uuid.UUID) -> ResumeResponse:
        """Get a resume by ID."""
        resume = await self.resume_repo.get_by_id(resume_id)
        if resume is None:
            raise NotFoundException("Resume", str(resume_id))
        return ResumeResponse.model_validate(resume)

    async def list_resumes(
        self, candidate_id: uuid.UUID
    ) -> list[ResumeListResponse]:
        """List all resumes for a candidate."""
        resumes = await self.resume_repo.get_by_candidate(candidate_id)
        return [ResumeListResponse.model_validate(r) for r in resumes]

    async def get_version(
        self, version_id: uuid.UUID
    ) -> ResumeVersionResponse:
        """Get a specific resume version."""
        version = await self.version_repo.get_by_id(version_id)
        if version is None:
            raise NotFoundException("ResumeVersion", str(version_id))
        return ResumeVersionResponse.model_validate(version)

    async def set_primary(
        self, candidate_id: uuid.UUID, resume_id: uuid.UUID
    ) -> ResumeResponse:
        """Set a resume as the primary resume."""
        # Unset current primary
        current_primary = await self.resume_repo.get_primary(candidate_id)
        if current_primary:
            current_primary.is_primary = False

        # Set new primary
        resume = await self.resume_repo.get_by_id(resume_id)
        if resume is None:
            raise NotFoundException("Resume", str(resume_id))
        resume.is_primary = True
        await self.session.flush()

        return ResumeResponse.model_validate(resume)

    async def delete_resume(self, resume_id: uuid.UUID) -> bool:
        """Delete a resume and its S3 file."""
        resume = await self.resume_repo.get_by_id(resume_id)
        if resume is None:
            raise NotFoundException("Resume", str(resume_id))

        # Delete S3 files for all versions
        versions = await self.version_repo.get_versions(resume_id)
        for version in versions:
            await storage_service.delete_file(version.file_url)

        return await self.resume_repo.delete(resume_id)

    def _validate_file(
        self, file_name: str, content_type: str, file_size: int
    ) -> None:
        """Validate file type and size."""
        # Check extension
        extension = os.path.splitext(file_name)[1].lower()
        if extension not in settings.ALLOWED_RESUME_EXTENSIONS:
            raise ValidationException(
                f"File type '{extension}' not allowed. "
                f"Allowed: {', '.join(settings.ALLOWED_RESUME_EXTENSIONS)}"
            )

        # Check content type
        if content_type not in ALLOWED_CONTENT_TYPES:
            raise ValidationException(
                f"Content type '{content_type}' not allowed"
            )

        # Check size
        if file_size > settings.max_upload_size_bytes:
            raise ValidationException(
                f"File size {file_size} exceeds maximum "
                f"of {settings.MAX_UPLOAD_SIZE_MB}MB"
            )

        # Check file size is not zero
        if file_size == 0:
            raise ValidationException("File is empty")
