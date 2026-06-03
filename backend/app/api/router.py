from fastapi import APIRouter

from app.api.routers import (
    auth,
    bugs,
    executions,
    health,
    integrations,
    projects,
    reports,
    requirements,
    reviews,
    test_cases,
    test_points,
    users,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(requirements.router, prefix="/requirements", tags=["requirements"])
api_router.include_router(reviews.router, prefix="/review-tasks", tags=["reviews"])
api_router.include_router(test_points.router, prefix="/test-points", tags=["test-points"])
api_router.include_router(test_cases.router, prefix="/test-cases", tags=["test-cases"])
api_router.include_router(executions.router, prefix="/executions", tags=["executions"])
api_router.include_router(bugs.router, prefix="/bugs", tags=["bugs"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
