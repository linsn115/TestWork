from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import ResponseEnvelope

router = APIRouter()


@router.get("/health", response_model=ResponseEnvelope)
async def health_check() -> ResponseEnvelope:
    settings = get_settings()
    return ResponseEnvelope.ok(
        {
            "name": settings.app_name,
            "environment": settings.environment,
            "status": "ok",
        }
    )
