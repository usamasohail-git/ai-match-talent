"""
API v1 router aggregating all endpoint modules.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    candidates,
    companies,
    jobs,
    matching,
    notifications,
    resumes,
    search,
)

api_v1_router = APIRouter()

# Include all endpoint routers
api_v1_router.include_router(auth.router)
api_v1_router.include_router(candidates.router)
api_v1_router.include_router(companies.router)
api_v1_router.include_router(jobs.router)
api_v1_router.include_router(resumes.router)
api_v1_router.include_router(matching.router)
api_v1_router.include_router(search.router)
api_v1_router.include_router(notifications.router)
api_v1_router.include_router(admin.router)
