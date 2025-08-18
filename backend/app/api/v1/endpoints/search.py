"""Search endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db
from app.models.user import User
from app.schemas.matching import SemanticSearchRequest, SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search"])

@router.post("/candidates", response_model=SearchResponse, summary="Search candidates")
async def search_candidates(data: SemanticSearchRequest, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = SearchService(session)
    result = await service.search_candidates(data.query, data.filters, data.limit)
    return SearchResponse(**result)

@router.post("/jobs", response_model=SearchResponse, summary="Search jobs")
async def search_jobs(data: SemanticSearchRequest, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    service = SearchService(session)
    result = await service.search_jobs(data.query, data.filters, data.limit)
    return SearchResponse(**result)
