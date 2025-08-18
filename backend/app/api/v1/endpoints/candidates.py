"""Candidate profile endpoints."""
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db, require_candidate
from app.core.exceptions import NotFoundException
from app.db.repositories.domain_repositories import CandidateProfileRepository
from app.models.user import User
from app.schemas.candidate import CandidateProfileCreate, CandidateProfileUpdate, CandidateProfileResponse

router = APIRouter(prefix="/candidates", tags=["Candidates"])

@router.get("/me", response_model=CandidateProfileResponse, summary="Get my candidate profile")
async def get_my_profile(current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    repo = CandidateProfileRepository(session)
    profile = await repo.get_by_user_id(current_user.id)
    if not profile:
        raise NotFoundException("CandidateProfile")
    return CandidateProfileResponse.model_validate(profile)

@router.post("/me", response_model=CandidateProfileResponse, status_code=status.HTTP_201_CREATED, summary="Create my candidate profile")
async def create_profile(data: CandidateProfileCreate, current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    repo = CandidateProfileRepository(session)
    existing = await repo.get_by_user_id(current_user.id)
    if existing:
        from app.core.exceptions import AlreadyExistsException
        raise AlreadyExistsException("CandidateProfile", "user_id", str(current_user.id))
    profile_data = data.model_dump()
    profile_data["user_id"] = current_user.id
    profile_data["skills"] = [s.model_dump() for s in data.skills] if data.skills else []
    profile = await repo.create(profile_data)
    return CandidateProfileResponse.model_validate(profile)

@router.put("/me", response_model=CandidateProfileResponse, summary="Update my candidate profile")
async def update_profile(data: CandidateProfileUpdate, current_user: User = Depends(require_candidate), session: AsyncSession = Depends(get_db)):
    repo = CandidateProfileRepository(session)
    profile = await repo.get_by_user_id(current_user.id)
    if not profile:
        raise NotFoundException("CandidateProfile")
    update_data = data.model_dump(exclude_unset=True)
    if "skills" in update_data and update_data["skills"]:
        update_data["skills"] = [s.model_dump() if hasattr(s, 'model_dump') else s for s in update_data["skills"]]
    for key, value in update_data.items():
        if value is not None and hasattr(profile, key):
            setattr(profile, key, value)
    await session.flush()
    await session.refresh(profile)
    return CandidateProfileResponse.model_validate(profile)

@router.get("/{candidate_id}", response_model=CandidateProfileResponse, summary="Get a candidate profile by ID")
async def get_candidate(candidate_id: uuid.UUID, current_user: User = Depends(get_current_active_user), session: AsyncSession = Depends(get_db)):
    repo = CandidateProfileRepository(session)
    profile = await repo.get_by_id(candidate_id)
    if not profile:
        raise NotFoundException("CandidateProfile", str(candidate_id))
    return CandidateProfileResponse.model_validate(profile)
