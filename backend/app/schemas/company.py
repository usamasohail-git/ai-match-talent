"""
Company schemas.
"""

import uuid

from pydantic import Field

from app.models.company import CompanySize
from app.schemas.common import BaseSchema, TimestampSchema


class CompanyCreate(BaseSchema):
    """Create company."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    industry: str | None = None
    size: CompanySize | None = None
    founded_year: int | None = None
    website: str | None = None
    logo_url: str | None = None
    headquarters: str | None = None
    locations: list[str] = []
    tech_stack: list[str] = []
    benefits: list[str] = []
    culture_values: list[str] = []


class CompanyUpdate(BaseSchema):
    """Update company."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    industry: str | None = None
    size: CompanySize | None = None
    founded_year: int | None = None
    website: str | None = None
    logo_url: str | None = None
    headquarters: str | None = None
    locations: list[str] | None = None
    tech_stack: list[str] | None = None
    benefits: list[str] | None = None
    culture_values: list[str] | None = None


class CompanyResponse(TimestampSchema):
    """Company response."""

    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    industry: str | None = None
    size: CompanySize | None = None
    founded_year: int | None = None
    website: str | None = None
    logo_url: str | None = None
    headquarters: str | None = None
    locations: list[str] = []
    tech_stack: list[str] = []
    benefits: list[str] = []
    culture_values: list[str] = []
    is_verified: bool = False
    is_active: bool = True


class CompanyListResponse(BaseSchema):
    """Compact company response for listings."""

    id: uuid.UUID
    name: str
    slug: str
    industry: str | None = None
    size: CompanySize | None = None
    logo_url: str | None = None
    headquarters: str | None = None
