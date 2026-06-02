from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.test_point import (
    TestPointConfirmRequest,
    TestPointGenerateRequest,
    TestPointSummary,
)
from app.services.test_points import (
    confirm_test_points,
    create_generated_test_points,
    get_test_point,
    list_test_point_versions,
    list_test_points,
)

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_test_points_endpoint(
    project_id: int | None = None,
    requirement_id: int | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [TestPointSummary(**item) for item in list_test_points(db, project_id, requirement_id)]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("/generate", response_model=ResponseEnvelope)
async def generate_test_points(
    payload: TestPointGenerateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_generated_test_points(db, payload.model_dump()))


@router.post("/confirm", response_model=ResponseEnvelope)
async def confirm_test_points_endpoint(
    payload: TestPointConfirmRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        confirm_test_points(db, payload.test_point_version_ids, payload.action, payload.reason)
    )


@router.get("/{test_point_id}", response_model=ResponseEnvelope)
async def get_test_point_detail(
    test_point_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_test_point(db, test_point_id))


@router.get("/{test_point_id}/versions", response_model=ResponseEnvelope)
async def list_test_point_versions_endpoint(
    test_point_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(list_test_point_versions(db, test_point_id))
