"""
Recruiter profile schemas.
"""

import uuid

from pydantic import Field

from app.schemas.common import BaseSchema, TimestampSchema


class RecruiterProfileCreate(BaseSchema):
    """Create recruiter profile."""

    title: str | None = None
    department: str | None = None
    phone: str | None = None
    company_id: uuid.UUID | None = None


class RecruiterProfileUpdate(BaseSchema):
    """Update recruiter profile."""

    title: str | None = None
    department: str | None = None
    phone: str | None = None
    company_id: uuid.UUID | None = None


class RecruiterProfileResponse(TimestampSchema):
    """Recruiter profile response."""

    id: uuid.UUID
    user_id: uuid.UUID
    company_id: uuid.UUID | None = None
    title: str | None = None
    department: str | None = None
    phone: str | None = None
