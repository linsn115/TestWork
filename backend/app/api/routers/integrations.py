from fastapi import APIRouter

from app.schemas.common import PaginatedPayload, ResponseEnvelope

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_integrations() -> ResponseEnvelope:
    payload = PaginatedPayload(
        items=[
            {"integration_type": "JIRA", "config_name": "jira-default", "status": "ENABLED"},
            {"integration_type": "JENKINS", "config_name": "jenkins-regression", "status": "ENABLED"},
        ],
        total=2,
        page=1,
        page_size=20,
    )
    return ResponseEnvelope.ok(payload)
