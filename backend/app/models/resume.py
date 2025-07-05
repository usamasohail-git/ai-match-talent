"""
Resume and resume version models.

Supports resume versioning so candidates can maintain multiple
versions and track processing status.
"""

import enum
import uuid

from sqlalchemy import (
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class ResumeStatus(str, enum.Enum):
    """Resume processing status."""

    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PARSED = "parsed"
    EMBEDDING_GENERATED = "embedding_generated"
    PERSONA_GENERATED = "persona_generated"
    COMPLETED = "completed"
    FAILED = "failed"


class Resume(Base, UUIDMixin, TimestampMixin):
    """Resume metadata and current version tracking."""

    __tablename__ = "resumes"

    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="My Resume",
    )
    current_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    status: Mapped[ResumeStatus] = mapped_column(
        Enum(ResumeStatus),
        default=ResumeStatus.UPLOADED,
        nullable=False,
        index=True,
    )
    is_primary: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )
    version_count: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    # Relationships
    candidate: Mapped["CandidateProfile"] = relationship(
        "CandidateProfile",
        back_populates="resumes",
    )
    versions: Mapped[list["ResumeVersion"]] = relationship(
        "ResumeVersion",
        back_populates="resume",
        lazy="dynamic",
        order_by="ResumeVersion.version.desc()",
    )

    def __repr__(self) -> str:
        return f"<Resume(id={self.id}, status={self.status})>"


class ResumeVersion(Base, UUIDMixin, TimestampMixin):
    """Individual resume version with extracted content."""

    __tablename__ = "resume_versions"

    resume_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )
    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    file_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="File size in bytes",
    )
    file_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        doc="MIME type or extension",
    )
    raw_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Extracted raw text from the document",
    )
    parsed_data: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="Structured data extracted from resume",
    )
    extraction_metadata: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        doc="Metadata about the extraction process",
    )

    # Relationships
    resume: Mapped["Resume"] = relationship(
        "Resume",
        back_populates="versions",
    )

    def __repr__(self) -> str:
        return f"<ResumeVersion(id={self.id}, version={self.version})>"
