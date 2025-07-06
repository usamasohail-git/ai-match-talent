"""
Embedding model with pgvector support.

Stores vector embeddings for semantic search and matching.
Supports different embedding types (resume, persona, job description).
"""

import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin

# pgvector column type — imported at migration time
# from pgvector.sqlalchemy import Vector


class EmbeddingType(str, enum.Enum):
    """Types of embeddings stored."""

    RESUME_FULL = "resume_full"
    RESUME_SKILLS = "resume_skills"
    RESUME_EXPERIENCE = "resume_experience"
    CANDIDATE_PERSONA = "candidate_persona"
    JOB_DESCRIPTION = "job_description"
    JOB_REQUIREMENTS = "job_requirements"
    JOB_PERSONA = "job_persona"


class EntityType(str, enum.Enum):
    """Entity types that can have embeddings."""

    CANDIDATE = "candidate"
    JOB = "job"
    RESUME_VERSION = "resume_version"


class Embedding(Base, UUIDMixin, TimestampMixin):
    """Vector embedding storage with pgvector.

    Each embedding is associated with an entity (candidate, job, or resume version)
    and has a specific embedding type indicating what content was embedded.
    """

    __tablename__ = "embeddings"

    entity_type: Mapped[EntityType] = mapped_column(
        Enum(EntityType),
        nullable=False,
        index=True,
    )
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    embedding_type: Mapped[EmbeddingType] = mapped_column(
        Enum(EmbeddingType),
        nullable=False,
        index=True,
    )
    # Vector column — dimension set based on model configuration
    # Using TEXT to store serialized vector; pgvector column created in migration
    vector_data: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
        doc="Serialized vector data (pgvector column in migration)",
    )
    dimension: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="Embedding vector dimension",
    )
    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="Model used to generate this embedding",
    )
    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<Embedding(id={self.id}, entity_type={self.entity_type}, "
            f"embedding_type={self.embedding_type})>"
        )
