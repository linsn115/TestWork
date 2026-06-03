from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.user import UserCreateRequest
from app.services.users import create_user as create_user_service
from app.services.users import list_users as list_users_service

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_users(db: Session = Depends(get_db)) -> ResponseEnvelope:
    items = list_users_service(db)
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("", response_model=ResponseEnvelope)
async def create_user_endpoint(
    payload: UserCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_user_service(db, payload.model_dump()))
