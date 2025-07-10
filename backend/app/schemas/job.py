"""
Job schemas.
"""

import uuid
from datetime import datetime

from pydantic import Field

from app.models.job import EmploymentType, JobStatus
from app.schemas.common import BaseSchema, TimestampSchema


class JobCreate(BaseSchema):
    """Create job listing."""

    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    company_id: uuid.UUID
    requirements: list[str] = []
    nice_to_have: list[str] = []
    responsibilities: list[str] = []
    required_skills: list[str] = []
    experience_level: str | None = None
    min_experience_years: int | None = None
    max_experience_years: int | None = None
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str = "USD"
    show_salary: bool = True
    location: str | None = None
    remote_preference: str | None = None
    visa_sponsorship: bool = False
    benefits: list[str] = []
    tech_stack: list[str] = []
    department: str | None = None
    team_size: int | None = None


class JobUpdate(BaseSchema):
    """Update job listing."""

    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    requirements: list[str] | None = None
    nice_to_have: list[str] | None = None
    responsibilities: list[str] | None = None
    required_skills: list[str] | None = None
    experience_level: str | None = None
    min_experience_years: int | None = None
    max_experience_years: int | None = None
    employment_type: EmploymentType | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    show_salary: bool | None = None
    location: str | None = None
    remote_preference: str | None = None
    visa_sponsorship: bool | None = None
    benefits: list[str] | None = None
    tech_stack: list[str] | None = None
    department: str | None = None
    team_size: int | None = None
    status: JobStatus | None = None


class JobResponse(TimestampSchema):
    """Full job response."""

    id: uuid.UUID
    company_id: uuid.UUID
    posted_by: uuid.UUID
    title: str
    slug: str
    description: str
    requirements: list[str] = []
    nice_to_have: list[str] = []
    responsibilities: list[str] = []
    required_skills: list[str] = []
    experience_level: str | None = None
    min_experience_years: int | None = None
    max_experience_years: int | None = None
    employment_type: EmploymentType
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str = "USD"
    show_salary: bool = True
    location: str | None = None
    remote_preference: str | None = None
    visa_sponsorship: bool = False
    benefits: list[str] = []
    tech_stack: list[str] = []
    department: str | None = None
    team_size: int | None = None
    status: JobStatus
    application_count: int = 0
    view_count: int = 0
    expires_at: datetime | None = None


class JobListResponse(BaseSchema):
    """Compact job response for listings."""

    id: uuid.UUID
    company_id: uuid.UUID
    title: str
    slug: str
    location: str | None = None
    remote_preference: str | None = None
    employment_type: EmploymentType
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str = "USD"
    show_salary: bool = True
    experience_level: str | None = None
    status: JobStatus
    created_at: datetime
