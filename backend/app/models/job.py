"""
Job model.

Stores job listings with requirements, salary ranges,
and employment details.
"""

import enum
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class EmploymentType(str, enum.Enum):
    """Employment type options."""

    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    FREELANCE = "freelance"
    INTERNSHIP = "internship"


class JobStatus(str, enum.Enum):
    """Job listing status."""

    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    ARCHIVED = "archived"


class Job(Base, UUIDMixin, TimestampMixin):
    """Job listing model with detailed requirements and preferences."""

    __tablename__ = "jobs"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    posted_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    slug: Mapped[str] = mapped_column(
        String(300),
        unique=True,
        nullable=False,
        index=True,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    requirements: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        doc="Required qualifications and skills",
    )
    nice_to_have: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    responsibilities: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    required_skills: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    experience_level: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    min_experience_years: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    max_experience_years: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    employment_type: Mapped[EmploymentType] = mapped_column(
        Enum(EmploymentType),
        default=EmploymentType.FULL_TIME,
        nullable=False,
    )
    salary_min: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    salary_max: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    salary_currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False,
    )
    show_salary: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    remote_preference: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    visa_sponsorship: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    benefits: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    tech_stack: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    department: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    team_size: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus),
        default=JobStatus.DRAFT,
        nullable=False,
        index=True,
    )
    application_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    view_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    expires_at: Mapped[str | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="jobs",
    )
    persona: Mapped["JobPersona | None"] = relationship(
        "JobPersona",
        back_populates="job",
        uselist=False,
        lazy="selectin",
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="job",
        lazy="dynamic",
    )
    matches: Mapped[list["Match"]] = relationship(
        "Match",
        back_populates="job",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Job(id={self.id}, title={self.title}, status={self.status})>"
