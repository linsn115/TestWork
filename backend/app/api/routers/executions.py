from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.execution import (
    ExecutionJobDetail,
    ExecutionJobCreateRequest,
    ExecutionJobSummary,
    ExecutionPlanDetail,
    ExecutionPlanCreateRequest,
    ExecutionPlanSummary,
)
from app.services.executions import (
    create_execution_job,
    create_execution_plan,
    get_execution_job,
    get_execution_plan,
    list_execution_jobs,
    list_execution_plans,
)

router = APIRouter()


@router.get("/plans", response_model=ResponseEnvelope)
async def list_execution_plans_endpoint(
    project_id: int | None = None,
    release_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        ExecutionPlanSummary(**item)
        for item in list_execution_plans(
            db, project_id=project_id, release_id=release_id, status=status
        )
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("/plans", response_model=ResponseEnvelope)
async def create_execution_plan_endpoint(
    payload: ExecutionPlanCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_execution_plan(db, payload.model_dump()))


@router.get("/plans/{execution_plan_id}", response_model=ResponseEnvelope)
async def get_execution_plan_endpoint(
    execution_plan_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(ExecutionPlanDetail(**get_execution_plan(db, execution_plan_id)))


@router.get("/jobs", response_model=ResponseEnvelope)
async def list_execution_jobs_endpoint(
    project_id: int | None = None,
    execution_plan_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        ExecutionJobSummary(**item)
        for item in list_execution_jobs(
            db,
            project_id=project_id,
            execution_plan_id=execution_plan_id,
            status=status,
        )
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("/jobs", response_model=ResponseEnvelope)
async def create_execution_job_endpoint(
    payload: ExecutionJobCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_execution_job(db, payload.model_dump()))


@router.get("/jobs/{execution_job_id}", response_model=ResponseEnvelope)
async def get_execution_job_endpoint(
    execution_job_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(ExecutionJobDetail(**get_execution_job(db, execution_job_id)))
