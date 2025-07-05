"""
Matching, application, and persona models.

Core models for the AI matching engine including match scores,
applications, and AI-generated personas.
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


# ── Application ──────────────────────────────────────────────────


class ApplicationStatus(str, enum.Enum):
    """Application lifecycle stages."""

    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    ASSESSMENT = "assessment"
    OFFER = "offer"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class Application(Base, UUIDMixin, TimestampMixin):
    """Job application tracking."""

    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("candidate_id", "job_id", name="uq_candidate_job_application"),
    )

    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[ApplicationStatus] = mapped_column(
        Enum(ApplicationStatus),
        default=ApplicationStatus.APPLIED,
        nullable=False,
        index=True,
    )
    cover_letter: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    resume_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("resume_versions.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Recruiter notes on application",
    )
    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships
    candidate: Mapped["CandidateProfile"] = relationship(
        "CandidateProfile",
        back_populates="applications",
    )
    job: Mapped["Job"] = relationship(
        "Job",
        back_populates="applications",
    )

    def __repr__(self) -> str:
        return f"<Application(id={self.id}, status={self.status})>"


# ── Match ────────────────────────────────────────────────────────


class Match(Base, UUIDMixin, TimestampMixin):
    """AI-generated match between candidate and job with scoring breakdown."""

    __tablename__ = "matches"
    __table_args__ = (
        UniqueConstraint("candidate_id", "job_id", name="uq_candidate_job_match"),
    )

    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    overall_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        index=True,
        doc="Overall match score 0-100",
    )
    skill_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        doc="Skills match score 0-100 (weight: 35%)",
    )
    experience_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        doc="Experience match score 0-100 (weight: 20%)",
    )
    similarity_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        doc="Semantic similarity score 0-100 (weight: 25%)",
    )
    location_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        doc="Location fit score 0-100 (weight: 10%)",
    )
    preference_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        doc="Preference alignment score 0-100 (weight: 10%)",
    )
    explanation: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="Detailed explanation of why matched",
    )
    match_reasons: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="List of specific match reasons",
    )
    is_mutual: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
        doc="Whether both sides show interest",
    )

    # Relationships
    candidate: Mapped["CandidateProfile"] = relationship(
        "CandidateProfile",
        back_populates="matches",
    )
    job: Mapped["Job"] = relationship(
        "Job",
        back_populates="matches",
    )

    def __repr__(self) -> str:
        return f"<Match(id={self.id}, score={self.overall_score})>"


# ── Personas ─────────────────────────────────────────────────────


class CandidatePersona(Base, UUIDMixin, TimestampMixin):
    """AI-generated candidate persona from resume and profile analysis."""

    __tablename__ = "candidate_personas"

    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    technical_strengths: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    leadership_signals: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    seniority_assessment: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    industry_fit: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    career_goals: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    growth_trajectory: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    raw_analysis: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="Full LLM analysis output",
    )
    model_used: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    # Relationships
    candidate: Mapped["CandidateProfile"] = relationship(
        "CandidateProfile",
        back_populates="persona",
    )

    def __repr__(self) -> str:
        return f"<CandidatePersona(id={self.id}, candidate_id={self.candidate_id})>"


class JobPersona(Base, UUIDMixin, TimestampMixin):
    """AI-generated job persona from job description analysis."""

    __tablename__ = "job_personas"

    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    candidate_archetype: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    seniority_expectation: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    skill_expectations: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    team_fit_indicators: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    hiring_intent_summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    raw_analysis: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )
    model_used: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    # Relationships
    job: Mapped["Job"] = relationship(
        "Job",
        back_populates="persona",
    )

    def __repr__(self) -> str:
        return f"<JobPersona(id={self.id}, job_id={self.job_id})>"
