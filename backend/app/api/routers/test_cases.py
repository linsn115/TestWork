from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.test_case import TestCaseGenerateRequest, TestCaseSummary
from app.services.test_cases import generate_test_cases, get_test_case, list_test_case_versions, list_test_cases

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_test_cases_endpoint(
    requirement_id: int | None = None, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    items = [TestCaseSummary(**item) for item in list_test_cases(db, requirement_id=requirement_id)]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.get("/{test_case_id}", response_model=ResponseEnvelope)
async def get_test_case_detail(test_case_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_test_case(db, test_case_id))


@router.get("/{test_case_id}/versions", response_model=ResponseEnvelope)
async def list_test_case_versions_endpoint(
    test_case_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(list_test_case_versions(db, test_case_id))


@router.post("/generate", response_model=ResponseEnvelope)
async def generate_test_cases_endpoint(
    payload: TestCaseGenerateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(generate_test_cases(db, payload.model_dump()))
