from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.report import ReportDetail, ReportGenerateRequest, ReportSummary
from app.services.reports import generate_report, get_report, list_reports

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_reports_endpoint(
    project_id: int | None = None,
    release_id: int | None = None,
    publish_status: str | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        ReportSummary(**item)
        for item in list_reports(
            db,
            project_id=project_id,
            release_id=release_id,
            publish_status=publish_status,
        )
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("/generate", response_model=ResponseEnvelope)
async def generate_report_endpoint(
    payload: ReportGenerateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(generate_report(db, payload.model_dump()))


@router.get("/{report_id}", response_model=ResponseEnvelope)
async def get_report_endpoint(report_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    return ResponseEnvelope.ok(ReportDetail(**get_report(db, report_id)))
