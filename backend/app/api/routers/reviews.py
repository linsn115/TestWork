from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.requirement import ReviewTaskSummary
from app.schemas.review import (
    ReviewCommentCreateRequest,
    ReviewConclusionRequest,
    ReviewIssueCreateRequest,
    ReviewIssueUpdateRequest,
    ReviewTaskCreateRequest,
)
from app.services.reviews import (
    add_review_comment,
    create_review_issue,
    create_review_task,
    get_review_drilldown,
    get_review_task,
    list_review_comments,
    list_review_issues,
    list_review_tasks,
    submit_review_conclusion,
    update_review_issue,
)

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_review_tasks_endpoint(
    project_id: int | None = None,
    requirement_id: int | None = None,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    items = [
        ReviewTaskSummary(**item)
        for item in list_review_tasks(db, project_id=project_id, requirement_id=requirement_id)
    ]
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("", response_model=ResponseEnvelope)
async def create_review_task_endpoint(
    payload: ReviewTaskCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_review_task(db, payload.model_dump()))


@router.get("/{review_task_id}", response_model=ResponseEnvelope)
async def get_review_task_detail(
    review_task_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_review_task(db, review_task_id))


@router.get("/{review_task_id}/drilldown", response_model=ResponseEnvelope)
async def get_review_drilldown_detail(
    review_task_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_review_drilldown(db, review_task_id))


@router.get("/{review_task_id}/comments", response_model=ResponseEnvelope)
async def list_review_comments_endpoint(
    review_task_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(list_review_comments(db, review_task_id))


@router.post("/{review_task_id}/comments", response_model=ResponseEnvelope)
async def add_review_comment_endpoint(
    review_task_id: int,
    payload: ReviewCommentCreateRequest,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(add_review_comment(db, review_task_id, payload.model_dump()))


@router.get("/{review_task_id}/issues", response_model=ResponseEnvelope)
async def list_review_issues_endpoint(
    review_task_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(list_review_issues(db, review_task_id))


@router.post("/{review_task_id}/issues", response_model=ResponseEnvelope)
async def create_review_issue_endpoint(
    review_task_id: int,
    payload: ReviewIssueCreateRequest,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_review_issue(db, review_task_id, payload.model_dump()))


@router.patch("/{review_task_id}/issues/{review_issue_id}", response_model=ResponseEnvelope)
async def update_review_issue_endpoint(
    review_task_id: int,
    review_issue_id: int,
    payload: ReviewIssueUpdateRequest,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(update_review_issue(db, review_task_id, review_issue_id, payload.model_dump()))


@router.post("/{review_task_id}/conclusion", response_model=ResponseEnvelope)
async def submit_review_conclusion_endpoint(
    review_task_id: int, payload: ReviewConclusionRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        submit_review_conclusion(db, review_task_id, payload.conclusion, payload.summary)
    )
