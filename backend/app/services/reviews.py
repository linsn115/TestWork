from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.requirement import Requirement, RequirementVersion
from app.db.models.review import ReviewComment, ReviewIssue, ReviewParticipant, ReviewTask
from app.db.models.user import User
from app.services.requirements import (
    get_requirement,
    get_requirement_version,
    seed_requirements,
    set_requirement_review_state,
)
from app.services.users import require_user, require_users


def _build_review_task_detail(db: Session, review: ReviewTask) -> dict:
    comment_count = db.scalar(
        select(func.count(ReviewComment.id)).where(
            ReviewComment.review_task_id == review.id, ReviewComment.is_deleted.is_(False)
        )
    )
    issue_count = db.scalar(
        select(func.count(ReviewIssue.id)).where(
            ReviewIssue.review_task_id == review.id, ReviewIssue.is_deleted.is_(False)
        )
    )
    participant_ids = db.scalars(
        select(ReviewParticipant.user_id).where(
            ReviewParticipant.review_task_id == review.id, ReviewParticipant.is_deleted.is_(False)
        )
    ).all()
    return {
        "review_task_id": review.id,
        "project_id": review.project_id,
        "requirement_id": review.requirement_id,
        "requirement_version_id": review.requirement_version_id,
        "title": review.title,
        "status": review.status,
        "conclusion": review.conclusion,
        "owner_id": review.owner_id,
        "deadline_at": review.deadline_at,
        "participant_user_ids": participant_ids,
        "summary": review.summary,
        "comment_count": comment_count or 0,
        "issue_count": issue_count or 0,
        "created_at": review.created_at.isoformat(),
        "updated_at": review.updated_at.isoformat(),
    }


def _require_review_entity(db: Session, review_task_id: int) -> ReviewTask:
    seed_reviews(db)
    review = db.scalar(
        select(ReviewTask).where(ReviewTask.id == review_task_id, ReviewTask.is_deleted.is_(False))
    )
    if not review:
        raise AppError("review task not found", status_code=404)
    return review


def seed_reviews(db: Session) -> None:
    seed_requirements(db)
    has_review = db.scalar(select(func.count(ReviewTask.id)).where(ReviewTask.is_deleted.is_(False)))
    if has_review:
        return
    requirement = db.scalar(select(Requirement).where(Requirement.requirement_code == "REQ-ATP-001"))
    version = db.scalar(
        select(RequirementVersion).where(
            RequirementVersion.requirement_id == requirement.id, RequirementVersion.version_no == 1
        )
    )
    review = ReviewTask(
        project_id=requirement.project_id,
        requirement_id=requirement.id,
        requirement_version_id=version.id,
        task_no="RV-ATP-0001",
        title="Requirement review: Auto Test Platform phase 1",
        status="IN_PROGRESS",
        owner_id=requirement.owner_id,
    )
    db.add(review)
    db.flush()
    reviewer = db.scalar(
        select(User).where(User.username == "reviewer", User.is_deleted.is_(False))
    )
    if not reviewer:
        raise AppError("default reviewer not found", status_code=500)
    db.add_all(
        [
            ReviewParticipant(review_task_id=review.id, user_id=requirement.owner_id, role_type="OWNER"),
            ReviewParticipant(review_task_id=review.id, user_id=reviewer.id, role_type="REVIEWER"),
        ]
    )
    db.commit()


def list_review_tasks(
    db: Session, project_id: int | None = None, requirement_id: int | None = None
) -> list[dict]:
    seed_reviews(db)
    stmt = select(ReviewTask).where(ReviewTask.is_deleted.is_(False)).order_by(ReviewTask.id)
    if project_id is not None:
        stmt = stmt.where(ReviewTask.project_id == project_id)
    if requirement_id is not None:
        stmt = stmt.where(ReviewTask.requirement_id == requirement_id)
    return [_build_review_task_detail(db, item) for item in db.scalars(stmt).all()]


def get_review_task(db: Session, review_task_id: int) -> dict:
    return _build_review_task_detail(db, _require_review_entity(db, review_task_id))


def get_review_drilldown(db: Session, review_task_id: int) -> dict:
    review = _build_review_task_detail(db, _require_review_entity(db, review_task_id))
    comments = list_review_comments(db, review_task_id)
    issues = list_review_issues(db, review_task_id)
    return {
        **review,
        "comments": comments,
        "issues": issues,
    }


def create_review_task(db: Session, payload: dict) -> dict:
    seed_reviews(db)
    requirement = get_requirement(db, payload["requirement_id"])
    get_requirement_version(db, payload["requirement_id"], payload["requirement_version_id"])
    if payload["project_id"] != requirement["project_id"]:
        raise AppError("project does not match requirement", status_code=400)
    require_user(db, payload.get("owner_id") or requirement["owner_id"], "owner not found")
    require_users(db, payload.get("participant_user_ids", []), "participant not found")

    sequence = (db.scalar(select(func.count(ReviewTask.id))) or 0) + 1
    task_no = f"RV-{payload['project_id']}-{sequence:04d}"
    review = ReviewTask(
        project_id=payload["project_id"],
        requirement_id=payload["requirement_id"],
        requirement_version_id=payload["requirement_version_id"],
        task_no=task_no,
        title=payload["title"],
        status="IN_PROGRESS",
        owner_id=payload.get("owner_id") or requirement["owner_id"],
        deadline_at=payload.get("deadline_at"),
    )
    db.add(review)
    db.flush()
    for user_id in payload.get("participant_user_ids", []):
        db.add(
            ReviewParticipant(
                review_task_id=review.id,
                user_id=user_id,
                role_type="REVIEWER",
                response_status="PENDING",
            )
        )
    db.commit()
    set_requirement_review_state(
        db, review.requirement_id, review.requirement_version_id, "IN_REVIEW"
    )
    db.refresh(review)
    return _build_review_task_detail(db, review)


def add_review_comment(db: Session, review_task_id: int, payload: dict) -> dict:
    review = _require_review_entity(db, review_task_id)
    if payload["requirement_version_id"] != review.requirement_version_id:
        raise AppError("comment version does not match review task", status_code=400)
    comment = ReviewComment(
        review_task_id=review_task_id,
        requirement_version_id=payload["requirement_version_id"],
        anchor_type=payload["anchor_type"],
        anchor_ref=payload.get("anchor_ref"),
        content=payload["content"],
        comment_type=payload.get("comment_type", "NORMAL"),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return {
        "review_comment_id": comment.id,
        "review_task_id": comment.review_task_id,
        "requirement_version_id": comment.requirement_version_id,
        "anchor_type": comment.anchor_type,
        "anchor_ref": comment.anchor_ref,
        "content": comment.content,
        "comment_type": comment.comment_type,
        "created_at": comment.created_at.isoformat(),
        "updated_at": comment.updated_at.isoformat(),
    }


def list_review_comments(db: Session, review_task_id: int) -> list[dict]:
    _require_review_entity(db, review_task_id)
    comments = db.scalars(
        select(ReviewComment)
        .where(ReviewComment.review_task_id == review_task_id, ReviewComment.is_deleted.is_(False))
        .order_by(ReviewComment.id)
    ).all()
    return [
        {
            "review_comment_id": item.id,
            "review_task_id": item.review_task_id,
            "requirement_version_id": item.requirement_version_id,
            "anchor_type": item.anchor_type,
            "anchor_ref": item.anchor_ref,
            "content": item.content,
            "comment_type": item.comment_type,
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat(),
        }
        for item in comments
    ]


def list_review_issues(db: Session, review_task_id: int) -> list[dict]:
    _require_review_entity(db, review_task_id)
    issues = db.scalars(
        select(ReviewIssue)
        .where(ReviewIssue.review_task_id == review_task_id, ReviewIssue.is_deleted.is_(False))
        .order_by(ReviewIssue.id)
    ).all()
    return [
        {
            "review_issue_id": item.id,
            "review_task_id": item.review_task_id,
            "issue_type": item.issue_type,
            "severity": item.severity,
            "title": item.title,
            "description": item.description,
            "owner_id": item.owner_id,
            "status": item.status,
            "resolution": item.resolution,
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat(),
        }
        for item in issues
    ]


def create_review_issue(db: Session, review_task_id: int, payload: dict) -> dict:
    _require_review_entity(db, review_task_id)
    issue = ReviewIssue(
        review_task_id=review_task_id,
        issue_type=payload["issue_type"],
        severity=payload.get("severity"),
        title=payload["title"],
        description=payload.get("description"),
        owner_id=payload.get("owner_id"),
        status="OPEN",
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return {
        "review_issue_id": issue.id,
        "review_task_id": issue.review_task_id,
        "issue_type": issue.issue_type,
        "severity": issue.severity,
        "title": issue.title,
        "description": issue.description,
        "owner_id": issue.owner_id,
        "status": issue.status,
        "resolution": issue.resolution,
        "created_at": issue.created_at.isoformat(),
        "updated_at": issue.updated_at.isoformat(),
    }


def update_review_issue(db: Session, review_task_id: int, review_issue_id: int, payload: dict) -> dict:
    _require_review_entity(db, review_task_id)
    issue = db.scalar(
        select(ReviewIssue).where(
            ReviewIssue.id == review_issue_id,
            ReviewIssue.review_task_id == review_task_id,
            ReviewIssue.is_deleted.is_(False),
        )
    )
    if not issue:
        raise AppError("review issue not found", status_code=404)
    issue.status = payload["status"]
    issue.resolution = payload.get("resolution")
    db.commit()
    db.refresh(issue)
    return {
        "review_issue_id": issue.id,
        "review_task_id": issue.review_task_id,
        "issue_type": issue.issue_type,
        "severity": issue.severity,
        "title": issue.title,
        "description": issue.description,
        "owner_id": issue.owner_id,
        "status": issue.status,
        "resolution": issue.resolution,
        "created_at": issue.created_at.isoformat(),
        "updated_at": issue.updated_at.isoformat(),
    }


def submit_review_conclusion(
    db: Session, review_task_id: int, conclusion: str, summary: str | None
) -> dict:
    review = _require_review_entity(db, review_task_id)
    if conclusion not in {"PASS", "CONDITIONAL_PASS", "REJECT"}:
        raise AppError("invalid review conclusion", status_code=400)

    blocking_open = db.scalar(
        select(func.count(ReviewIssue.id)).where(
            ReviewIssue.review_task_id == review_task_id,
            ReviewIssue.issue_type == "BLOCKING",
            ReviewIssue.status != "CLOSED",
            ReviewIssue.is_deleted.is_(False),
        )
    )
    if conclusion in {"PASS", "CONDITIONAL_PASS"} and blocking_open:
        raise AppError("blocking issue exists", status_code=409)

    review.conclusion = conclusion
    review.summary = summary
    review.status = "COMPLETED"
    db.commit()

    review_state = "REJECTED" if conclusion == "REJECT" else "APPROVED"
    set_requirement_review_state(db, review.requirement_id, review.requirement_version_id, review_state)
    db.refresh(review)
    return _build_review_task_detail(db, review)
