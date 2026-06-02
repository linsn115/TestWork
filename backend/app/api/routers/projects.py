from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.project import ProjectCreateRequest, ProjectUpdateRequest
from app.services.projects import (
    create_project as create_project_service,
    get_project as get_project_service,
    list_projects as list_projects_service,
    update_project as update_project_service,
)

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_projects(
    status: str | None = None, owner_id: int | None = None, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    items = list_projects_service(db, status=status, owner_id=owner_id)
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("", response_model=ResponseEnvelope)
async def create_project_endpoint(
    payload: ProjectCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_project_service(db, payload.model_dump()))


@router.get("/{project_id}", response_model=ResponseEnvelope)
async def get_project_detail(project_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_project_service(db, project_id))


@router.put("/{project_id}", response_model=ResponseEnvelope)
async def update_project_detail(
    project_id: int, payload: ProjectUpdateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        update_project_service(db, project_id, payload.model_dump(exclude_none=True))
    )
