from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.project import Project
from app.db.models.requirement import Requirement
from app.db.models.review import ReviewTask
from app.db.models.test_point import TestPoint
from app.db.models.user import User


def _normalize_project_code(project_code: str) -> str:
    return project_code.strip().upper()


def _build_project_detail(db: Session, project: Project) -> dict:
    project_id = project.id
    requirement_count = db.scalar(
        select(func.count(Requirement.id)).where(
            Requirement.project_id == project_id, Requirement.is_deleted.is_(False)
        )
    )
    review_task_count = db.scalar(
        select(func.count(ReviewTask.id)).where(
            ReviewTask.project_id == project_id, ReviewTask.is_deleted.is_(False)
        )
    )
    test_point_count = db.scalar(
        select(func.count(TestPoint.id)).where(
            TestPoint.project_id == project_id, TestPoint.is_deleted.is_(False)
        )
    )
    return {
        "project_id": project.id,
        "project_code": project.project_code,
        "project_name": project.project_name,
        "status": project.status,
        "owner_id": project.owner_id,
        "description": project.description,
        "requirement_count": requirement_count or 0,
        "review_task_count": review_task_count or 0,
        "test_point_count": test_point_count or 0,
    }


def seed_projects(db: Session) -> None:
    has_project = db.scalar(select(func.count(Project.id)).where(Project.is_deleted.is_(False)))
    if has_project:
        return

    owner = User(username="owner", display_name="Default Owner", email="owner@example.com")
    db.add(owner)
    db.flush()
    db.add(
        Project(
            project_code="ATP",
            project_name="Auto Test Platform",
            status="IN_PROGRESS",
            owner_id=owner.id,
            description="Phase 1 delivery for the automated test platform.",
        )
    )
    db.commit()


def list_projects(db: Session, status: str | None = None, owner_id: int | None = None) -> list[dict]:
    seed_projects(db)
    stmt = select(Project).where(Project.is_deleted.is_(False)).order_by(Project.id)
    if status is not None:
        stmt = stmt.where(Project.status == status)
    if owner_id is not None:
        stmt = stmt.where(Project.owner_id == owner_id)
    items = db.scalars(stmt).all()
    return [_build_project_detail(db, item) for item in items]


def get_project(db: Session, project_id: int) -> dict:
    seed_projects(db)
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.is_deleted.is_(False))
    )
    if not project:
        raise AppError("project not found", status_code=404)
    return _build_project_detail(db, project)


def create_project(db: Session, payload: dict) -> dict:
    seed_projects(db)
    normalized_code = _normalize_project_code(payload["project_code"])
    exists = db.scalar(
        select(Project.id).where(
            Project.project_code == normalized_code, Project.is_deleted.is_(False)
        )
    )
    if exists:
        raise AppError("project code already exists", status_code=409)

    project = Project(
        project_code=normalized_code,
        project_name=payload["project_name"],
        status=payload.get("status", "PLANNING"),
        owner_id=payload["owner_id"],
        description=payload.get("description"),
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return _build_project_detail(db, project)


def update_project(db: Session, project_id: int, payload: dict) -> dict:
    seed_projects(db)
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.is_deleted.is_(False))
    )
    if not project:
        raise AppError("project not found", status_code=404)

    project.project_name = payload.get("project_name", project.project_name)
    project.owner_id = payload.get("owner_id", project.owner_id)
    project.status = payload.get("status", project.status)
    project.description = payload.get("description", project.description)
    db.commit()
    db.refresh(project)
    return _build_project_detail(db, project)
