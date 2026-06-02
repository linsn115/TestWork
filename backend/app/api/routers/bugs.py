from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.bug import BugAutoCreateRequest, BugDetail, BugSummary
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.services.bugs import auto_create_bug, get_bug, list_bugs

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_bugs_endpoint(
    project_id: int | None = None,
    requirement_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        BugSummary(**item)
        for item in list_bugs(
            db, project_id=project_id, requirement_id=requirement_id, status=status
        )
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("/auto-create", response_model=ResponseEnvelope)
async def auto_create_bug_endpoint(
    payload: BugAutoCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(auto_create_bug(db, payload.model_dump()))


@router.get("/{bug_id}", response_model=ResponseEnvelope)
async def get_bug_endpoint(bug_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    return ResponseEnvelope.ok(BugDetail(**get_bug(db, bug_id)))
