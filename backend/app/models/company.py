"""
Company model.

Stores company information for recruiter organizations.
"""

import enum

from sqlalchemy import Boolean, Enum, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class CompanySize(str, enum.Enum):
    """Company size categories."""

    STARTUP = "startup"          # 1-10
    SMALL = "small"              # 11-50
    MEDIUM = "medium"            # 51-200
    LARGE = "large"              # 201-1000
    ENTERPRISE = "enterprise"    # 1000+


class Company(Base, UUIDMixin, TimestampMixin):
    """Company entity for job postings."""

    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    slug: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    industry: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    size: Mapped[CompanySize | None] = mapped_column(
        Enum(CompanySize),
        nullable=True,
    )
    founded_year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    website: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    logo_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    headquarters: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    locations: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    tech_stack: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    benefits: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    culture_values: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Relationships
    recruiters: Mapped[list["RecruiterProfile"]] = relationship(
        "RecruiterProfile",
        back_populates="company",
        lazy="dynamic",
    )
    jobs: Mapped[list["Job"]] = relationship(
        "Job",
        back_populates="company",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Company(id={self.id}, name={self.name})>"
