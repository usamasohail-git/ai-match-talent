"""
Matching and recommendation schemas.
"""

import uuid
from datetime import datetime
from typing import Any

from pydantic import Field

from app.models.matching import ApplicationStatus
from app.schemas.common import BaseSchema, TimestampSchema


# ── Match Schemas ────────────────────────────────────────────────


class MatchScoreBreakdown(BaseSchema):
    """Detailed match score breakdown."""

    overall_score: float = Field(..., ge=0, le=100)
    skill_score: float = Field(..., ge=0, le=100)
    experience_score: float = Field(..., ge=0, le=100)
    similarity_score: float = Field(..., ge=0, le=100)
    location_score: float = Field(..., ge=0, le=100)
    preference_score: float = Field(..., ge=0, le=100)


class MatchReason(BaseSchema):
    """Individual match reason for explainability."""

    category: str
    reason: str
    score_impact: float | None = None


class MatchResponse(TimestampSchema):
    """Full match response with explainability."""

    id: uuid.UUID
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    overall_score: float
    skill_score: float
    experience_score: float
    similarity_score: float
    location_score: float
    preference_score: float
    explanation: dict[str, Any] | None = None
    match_reasons: list[MatchReason] = []
    is_mutual: bool = False


class MatchListResponse(BaseSchema):
    """Compact match for listings."""

    id: uuid.UUID
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    overall_score: float
    is_mutual: bool = False
    created_at: datetime


# ── Application Schemas ──────────────────────────────────────────


class ApplicationCreate(BaseSchema):
    """Create application."""

    job_id: uuid.UUID
    cover_letter: str | None = None
    resume_version_id: uuid.UUID | None = None


class ApplicationUpdateStatus(BaseSchema):
    """Update application status (recruiter)."""

    status: ApplicationStatus
    notes: str | None = None


class ApplicationResponse(TimestampSchema):
    """Application response."""

    id: uuid.UUID
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    status: ApplicationStatus
    cover_letter: str | None = None
    resume_version_id: uuid.UUID | None = None
    notes: str | None = None
    applied_at: datetime
    reviewed_at: datetime | None = None


# ── Search Schemas ───────────────────────────────────────────────


class SemanticSearchRequest(BaseSchema):
    """Natural language search request."""

    query: str = Field(..., min_length=3, max_length=500)
    filters: dict[str, Any] | None = None
    limit: int = Field(default=20, ge=1, le=100)


class SearchResultItem(BaseSchema):
    """Individual search result."""

    entity_id: uuid.UUID
    entity_type: str
    score: float
    highlights: dict[str, Any] = {}


class SearchResponse(BaseSchema):
    """Search response."""

    query: str
    results: list[SearchResultItem]
    total: int
    response_time_ms: int


# ── Recommendation Schemas ───────────────────────────────────────


class RecommendationResponse(BaseSchema):
    """AI recommendation response."""

    entity_id: uuid.UUID
    entity_type: str
    score: float
    reasons: list[str] = []
    explanation: str | None = None
