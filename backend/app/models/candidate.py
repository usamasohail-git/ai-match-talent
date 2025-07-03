"""
Candidate profile model.

Stores detailed candidate information including skills, experience,
preferences, and career goals.
"""

import enum
import uuid

from sqlalchemy import (
    Boolean,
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


class RemotePreference(str, enum.Enum):
    """Remote work preference options."""

    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"
    FLEXIBLE = "flexible"


class ExperienceLevel(str, enum.Enum):
    """Experience level categories."""

    INTERN = "intern"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    STAFF = "staff"
    PRINCIPAL = "principal"
    EXECUTIVE = "executive"


class CandidateProfile(Base, UUIDMixin, TimestampMixin):
    """Detailed candidate profile with skills, experience, and preferences."""

    __tablename__ = "candidate_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    headline: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    experience_level: Mapped[ExperienceLevel | None] = mapped_column(
        Enum(ExperienceLevel),
        nullable=True,
    )
    experience_years: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    skills: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of skills with proficiency levels",
    )
    desired_role: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    desired_salary_min: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    desired_salary_max: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    salary_currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False,
    )
    preferred_industries: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    country: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    remote_preference: Mapped[RemotePreference | None] = mapped_column(
        Enum(RemotePreference),
        nullable=True,
    )
    willing_to_relocate: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    visa_required: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    education: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of education entries",
    )
    experience: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of work experience entries",
    )
    certifications: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    languages: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    career_goals: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    portfolio_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    linkedin_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    github_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    is_open_to_work: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    profile_completeness: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        doc="Profile completeness percentage 0-100",
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="candidate_profile",
    )
    resumes: Mapped[list["Resume"]] = relationship(
        "Resume",
        back_populates="candidate",
        lazy="dynamic",
    )
    persona: Mapped["CandidatePersona | None"] = relationship(
        "CandidatePersona",
        back_populates="candidate",
        uselist=False,
        lazy="selectin",
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="candidate",
        lazy="dynamic",
    )
    matches: Mapped[list["Match"]] = relationship(
        "Match",
        back_populates="candidate",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<CandidateProfile(id={self.id}, user_id={self.user_id})>"
