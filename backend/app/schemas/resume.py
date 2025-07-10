"""
Resume schemas.
"""

import uuid
from datetime import datetime

from pydantic import Field

from app.models.resume import ResumeStatus
from app.schemas.common import BaseSchema, TimestampSchema


class ResumeUploadResponse(TimestampSchema):
    """Response after resume upload."""

    id: uuid.UUID
    candidate_id: uuid.UUID
    title: str
    status: ResumeStatus
    version_count: int
    is_primary: bool


class ResumeResponse(TimestampSchema):
    """Full resume response."""

    id: uuid.UUID
    candidate_id: uuid.UUID
    title: str
    status: ResumeStatus
    is_primary: bool
    version_count: int
    current_version_id: uuid.UUID | None = None


class ResumeVersionResponse(TimestampSchema):
    """Resume version response."""

    id: uuid.UUID
    resume_id: uuid.UUID
    version: int
    file_name: str
    file_url: str
    file_size: int
    file_type: str
    raw_text: str | None = None
    parsed_data: dict | None = None


class ResumeListResponse(BaseSchema):
    """Compact resume for listings."""

    id: uuid.UUID
    title: str
    status: ResumeStatus
    is_primary: bool
    version_count: int
    created_at: datetime
    updated_at: datetime
