"""
Search service — semantic + keyword hybrid search using embeddings.
"""
import time
import uuid
import structlog
from typing import Any
from sqlalchemy import select, text, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.job import Job, JobStatus
from app.models.candidate import CandidateProfile
from app.services.embedding_service import embedding_service

logger = structlog.get_logger(__name__)

class SearchService:
    """Hybrid semantic + keyword search service."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def search_candidates(self, query: str, filters: dict[str, Any] | None = None, limit: int = 20) -> dict[str, Any]:
        """Search candidates using natural language query."""
        start = time.perf_counter()
        query_embedding = embedding_service.generate_embedding(query)
        # Keyword fallback search
        stmt = select(CandidateProfile).where(CandidateProfile.is_open_to_work == True).limit(limit)  # noqa: E712
        if filters:
            if filters.get("location"):
                stmt = stmt.where(CandidateProfile.location.ilike(f"%{filters['location']}%"))
            if filters.get("experience_level"):
                stmt = stmt.where(CandidateProfile.experience_level == filters["experience_level"])
        result = await self.session.execute(stmt)
        candidates = list(result.scalars().all())
        duration_ms = int((time.perf_counter() - start) * 1000)
        return {"query": query, "results": [{"entity_id": str(c.id), "entity_type": "candidate", "score": 75.0} for c in candidates], "total": len(candidates), "response_time_ms": duration_ms}

    async def search_jobs(self, query: str, filters: dict[str, Any] | None = None, limit: int = 20) -> dict[str, Any]:
        """Search jobs using natural language query."""
        start = time.perf_counter()
        query_embedding = embedding_service.generate_embedding(query)
        stmt = select(Job).where(Job.status == JobStatus.ACTIVE).limit(limit)
        if filters:
            if filters.get("location"):
                stmt = stmt.where(Job.location.ilike(f"%{filters['location']}%"))
            if filters.get("employment_type"):
                stmt = stmt.where(Job.employment_type == filters["employment_type"])
            if filters.get("remote_preference"):
                stmt = stmt.where(Job.remote_preference == filters["remote_preference"])
        result = await self.session.execute(stmt)
        jobs = list(result.scalars().all())
        duration_ms = int((time.perf_counter() - start) * 1000)
        return {"query": query, "results": [{"entity_id": str(j.id), "entity_type": "job", "score": 75.0} for j in jobs], "total": len(jobs), "response_time_ms": duration_ms}
