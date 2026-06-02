from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.requirement import RequirementSummary, RequirementVersionSummary
from app.schemas.requirement_commands import (
    RequirementBaselineRequest,
    RequirementCreateRequest,
    RequirementUpdateRequest,
)
from app.services.requirements import (
    create_requirement as create_requirement_service,
    get_requirement_drilldown as get_requirement_drilldown_service,
    get_requirement as get_requirement_service,
    get_requirement_version as get_requirement_version_service,
    list_requirement_versions as list_requirement_versions_service,
    list_requirements as list_requirements_service,
    publish_baseline as publish_baseline_service,
    requirement_relations as requirement_relations_service,
    update_requirement as update_requirement_service,
)

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_requirements_endpoint(
    project_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        RequirementSummary(**item)
        for item in list_requirements_service(db, project_id=project_id, status=status)
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("", response_model=ResponseEnvelope)
async def create_requirement_endpoint(
    payload: RequirementCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_requirement_service(db, payload.model_dump()))


@router.get("/{requirement_id}", response_model=ResponseEnvelope)
async def get_requirement_detail(
    requirement_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_requirement_service(db, requirement_id))


@router.get("/{requirement_id}/drilldown", response_model=ResponseEnvelope)
async def get_requirement_drilldown_detail(
    requirement_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_requirement_drilldown_service(db, requirement_id))


@router.put("/{requirement_id}", response_model=ResponseEnvelope)
async def update_requirement_endpoint(
    requirement_id: int, payload: RequirementUpdateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(update_requirement_service(db, requirement_id, payload.model_dump()))


@router.get("/{requirement_id}/versions", response_model=ResponseEnvelope)
async def list_requirement_versions_endpoint(
    requirement_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    versions = [
        RequirementVersionSummary(**item)
        for item in list_requirement_versions_service(db, requirement_id)
    ]
    return ResponseEnvelope.ok(versions)


@router.get("/{requirement_id}/versions/{requirement_version_id}", response_model=ResponseEnvelope)
async def get_requirement_version_detail(
    requirement_id: int, requirement_version_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        get_requirement_version_service(db, requirement_id, requirement_version_id)
    )


@router.post("/{requirement_id}/baseline", response_model=ResponseEnvelope)
async def publish_baseline_endpoint(
    requirement_id: int, payload: RequirementBaselineRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        publish_baseline_service(db, requirement_id, payload.requirement_version_id)
    )


@router.get("/{requirement_id}/relations", response_model=ResponseEnvelope)
async def get_requirement_relations(
    requirement_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(requirement_relations_service(db, requirement_id))
