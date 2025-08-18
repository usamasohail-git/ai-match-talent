"""Company CRUD endpoints."""
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, get_db, require_recruiter
from app.core.exceptions import NotFoundException
from app.db.repositories.domain_repositories import CompanyRepository
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse, CompanyListResponse
from app.schemas.common import PaginationParams, PaginatedResponse, SuccessResponse

router = APIRouter(prefix="/companies", tags=["Companies"])

@router.get("/", response_model=list[CompanyListResponse], summary="List companies")
async def list_companies(page: int = 1, page_size: int = 20, session: AsyncSession = Depends(get_db)):
    repo = CompanyRepository(session)
    companies = await repo.get_all(offset=(page - 1) * page_size, limit=page_size)
    return [CompanyListResponse.model_validate(c) for c in companies]

@router.post("/", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED, summary="Create a company")
async def create_company(data: CompanyCreate, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = CompanyRepository(session)
    import re
    slug = re.sub(r"[^a-z0-9]+", "-", data.name.lower()).strip("-")
    company_data = data.model_dump()
    company_data["slug"] = slug
    company = await repo.create(company_data)
    return CompanyResponse.model_validate(company)

@router.get("/{company_id}", response_model=CompanyResponse, summary="Get company by ID")
async def get_company(company_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    repo = CompanyRepository(session)
    company = await repo.get_by_id(company_id)
    if not company:
        raise NotFoundException("Company", str(company_id))
    return CompanyResponse.model_validate(company)

@router.put("/{company_id}", response_model=CompanyResponse, summary="Update company")
async def update_company(company_id: uuid.UUID, data: CompanyUpdate, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = CompanyRepository(session)
    company = await repo.update(company_id, data.model_dump(exclude_unset=True))
    if not company:
        raise NotFoundException("Company", str(company_id))
    return CompanyResponse.model_validate(company)

@router.delete("/{company_id}", response_model=SuccessResponse, summary="Delete company")
async def delete_company(company_id: uuid.UUID, current_user: User = Depends(require_recruiter), session: AsyncSession = Depends(get_db)):
    repo = CompanyRepository(session)
    deleted = await repo.delete(company_id)
    if not deleted:
        raise NotFoundException("Company", str(company_id))
    return SuccessResponse(message="Company deleted")
