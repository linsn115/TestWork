from fastapi import APIRouter

from app.schemas.auth import LoginRequest, TokenPayload, UserProfile
from app.schemas.common import ResponseEnvelope

router = APIRouter()


@router.post("/login", response_model=ResponseEnvelope)
async def login(payload: LoginRequest) -> ResponseEnvelope:
    token = TokenPayload(
        access_token=f"demo-access-token-for-{payload.username}",
        refresh_token=f"demo-refresh-token-for-{payload.username}",
        token_type="bearer",
        expires_in=7200,
    )
    return ResponseEnvelope.ok(token)


@router.get("/me", response_model=ResponseEnvelope)
async def get_current_user() -> ResponseEnvelope:
    user = UserProfile(
        user_id=1,
        username="demo.tester",
        display_name="Demo Tester",
        email="demo@example.com",
        roles=["TEST_ENGINEER", "QA_MANAGER"],
        project_ids=[1001],
    )
    return ResponseEnvelope.ok(user)
