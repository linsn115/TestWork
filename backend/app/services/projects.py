from sqlalchemy import func, select
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.exceptions import AppError
from app.db.models.project import Project
from app.db.models.requirement import Requirement
from app.db.models.review import ReviewTask
from app.db.models.test_point import TestPoint
from app.db.models.user import User
from app.db.models.context import Environment, Module, Release
from app.services.users import seed_users


def _normalize_project_code(project_code: str) -> str:
    return project_code.strip().upper()


def _require_owner(db: Session, owner_id: int | None) -> None:
    if owner_id is None:
        return
    owner = db.scalar(select(User.id).where(User.id == owner_id, User.is_deleted.is_(False)))
    if not owner:
        raise AppError("owner not found", status_code=404)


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
    seed_users(db)
    has_project = db.scalar(select(func.count(Project.id)).where(Project.is_deleted.is_(False)))
    if has_project:
        return

    owner = db.scalar(
        select(User).where(User.username == "owner", User.is_deleted.is_(False))
    )
    if not owner:
        raise AppError("default owner not found", status_code=500)
    project = Project(
        project_code="ATP",
        project_name="Auto Test Platform",
        status="IN_PROGRESS",
        owner_id=owner.id,
        description="Phase 1 delivery for the automated test platform.",
    )
    db.add(project)
    db.flush()
    release = Release(
        project_id=project.id,
        release_code="1.0.0",
        release_name="Release 1.0",
        status="IN_PROGRESS",
        baseline_locked=False,
        description="Initial seeded release.",
    )
    module = Module(
        project_id=project.id,
        parent_id=None,
        module_code="CORE",
        module_name="Core Module",
        path="/core",
        sort_no=1,
        status="ACTIVE",
    )
    environment = Environment(
        project_id=project.id,
        env_code="QA",
        env_name="QA Environment",
        env_type="TEST",
        base_url="https://qa.example.com",
        status="ACTIVE",
    )
    db.add_all(
        [
            release,
            module,
            environment,
        ]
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
    _require_owner(db, payload["owner_id"])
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
    db.flush()
    db.add_all(
        [
            Release(
                project_id=project.id,
                release_code="1.0.0",
                release_name=f"{project.project_name} Release 1.0",
                status="PLANNING",
                baseline_locked=False,
                description="Auto-created default release.",
            ),
            Module(
                project_id=project.id,
                parent_id=None,
                module_code="CORE",
                module_name="Core Module",
                path="/core",
                sort_no=1,
                status="ACTIVE",
            ),
            Environment(
                project_id=project.id,
                env_code="QA",
                env_name=f"{project.project_name} QA",
                env_type="TEST",
                base_url=None,
                status="ACTIVE",
            ),
        ]
    )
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

    if "owner_id" in payload:
        _require_owner(db, payload["owner_id"])
    project.project_name = payload.get("project_name", project.project_name)
    project.owner_id = payload.get("owner_id", project.owner_id)
    project.status = payload.get("status", project.status)
    project.description = payload.get("description", project.description)
    db.commit()
    db.refresh(project)
    return _build_project_detail(db, project)


def list_project_releases(db: Session, project_id: int) -> list[dict]:
    seed_projects(db)
    project = db.scalar(select(Project.id).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    items = db.scalars(
        select(Release)
        .where(Release.project_id == project_id, Release.is_deleted.is_(False))
        .order_by(Release.id)
    ).all()
    return [
        {
            "release_id": item.id,
            "project_id": item.project_id,
            "release_code": item.release_code,
            "release_name": item.release_name,
            "status": item.status,
        }
        for item in items
    ]


def list_project_environments(db: Session, project_id: int) -> list[dict]:
    seed_projects(db)
    project = db.scalar(select(Project.id).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    items = db.scalars(
        select(Environment)
        .where(Environment.project_id == project_id, Environment.is_deleted.is_(False))
        .order_by(Environment.id)
    ).all()
    return [
        {
            "environment_id": item.id,
            "project_id": item.project_id,
            "env_code": item.env_code,
            "env_name": item.env_name,
            "env_type": item.env_type,
            "status": item.status,
        }
        for item in items
    ]


def list_project_modules(db: Session, project_id: int) -> list[dict]:
    seed_projects(db)
    project = db.scalar(select(Project.id).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    items = db.scalars(
        select(Module)
        .where(Module.project_id == project_id, Module.is_deleted.is_(False))
        .order_by(Module.sort_no, Module.id)
    ).all()
    return [
        {
            "module_id": item.id,
            "project_id": item.project_id,
            "module_code": item.module_code,
            "module_name": item.module_name,
            "parent_id": item.parent_id,
            "status": item.status,
        }
        for item in items
    ]


def create_project_release(db: Session, project_id: int, payload: dict) -> dict:
    seed_projects(db)
    project = db.scalar(select(Project).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    release_code = payload["release_code"].strip()
    exists = db.scalar(
        select(Release.id).where(
            Release.project_id == project_id,
            Release.release_code == release_code,
            Release.is_deleted.is_(False),
        )
    )
    if exists:
        raise AppError("release code already exists", status_code=409)
    item = Release(
        project_id=project_id,
        release_code=release_code,
        release_name=payload["release_name"].strip(),
        status=payload.get("status", "PLANNING"),
        baseline_locked=False,
        description=payload.get("description"),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "release_id": item.id,
        "project_id": item.project_id,
        "release_code": item.release_code,
        "release_name": item.release_name,
        "status": item.status,
    }


def create_project_module(db: Session, project_id: int, payload: dict) -> dict:
    seed_projects(db)
    project = db.scalar(select(Project).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    module_code = payload["module_code"].strip()
    exists = db.scalar(
        select(Module.id).where(
            Module.project_id == project_id,
            Module.module_code == module_code,
            Module.is_deleted.is_(False),
        )
    )
    if exists:
        raise AppError("module code already exists", status_code=409)
    parent_id = payload.get("parent_id")
    if parent_id is not None:
        parent = db.scalar(
            select(Module.id).where(
                Module.id == parent_id,
                Module.project_id == project_id,
                Module.is_deleted.is_(False),
            )
        )
        if not parent:
            raise AppError("parent module not found", status_code=404)
    item = Module(
        project_id=project_id,
        parent_id=parent_id,
        module_code=module_code,
        module_name=payload["module_name"].strip(),
        path=payload.get("path"),
        sort_no=payload.get("sort_no", 0),
        status=payload.get("status", "ACTIVE"),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "module_id": item.id,
        "project_id": item.project_id,
        "module_code": item.module_code,
        "module_name": item.module_name,
        "parent_id": item.parent_id,
        "status": item.status,
    }


def create_project_environment(db: Session, project_id: int, payload: dict) -> dict:
    seed_projects(db)
    project = db.scalar(select(Project).where(Project.id == project_id, Project.is_deleted.is_(False)))
    if not project:
        raise AppError("project not found", status_code=404)
    env_code = payload["env_code"].strip()
    exists = db.scalar(
        select(Environment.id).where(
            Environment.project_id == project_id,
            Environment.env_code == env_code,
            Environment.is_deleted.is_(False),
        )
    )
    if exists:
        raise AppError("environment code already exists", status_code=409)
    item = Environment(
        project_id=project_id,
        env_code=env_code,
        env_name=payload["env_name"].strip(),
        env_type=payload["env_type"].strip(),
        base_url=payload.get("base_url"),
        status=payload.get("status", "ACTIVE"),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "environment_id": item.id,
        "project_id": item.project_id,
        "env_code": item.env_code,
        "env_name": item.env_name,
        "env_type": item.env_type,
        "status": item.status,
    }


def delete_project_release(db: Session, project_id: int, release_id: int) -> None:
    seed_projects(db)
    item = db.scalar(
        select(Release).where(
            Release.id == release_id,
            Release.project_id == project_id,
            Release.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("release not found", status_code=404)
    item.is_deleted = True
    item.deleted_at = datetime.now(timezone.utc)
    db.commit()


def delete_project_module(db: Session, project_id: int, module_id: int) -> None:
    seed_projects(db)
    item = db.scalar(
        select(Module).where(
            Module.id == module_id,
            Module.project_id == project_id,
            Module.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("module not found", status_code=404)
    item.is_deleted = True
    item.deleted_at = datetime.now(timezone.utc)
    db.commit()


def delete_project_environment(db: Session, project_id: int, environment_id: int) -> None:
    seed_projects(db)
    item = db.scalar(
        select(Environment).where(
            Environment.id == environment_id,
            Environment.project_id == project_id,
            Environment.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("environment not found", status_code=404)
    item.is_deleted = True
    item.deleted_at = datetime.now(timezone.utc)
    db.commit()


def update_project_release(db: Session, project_id: int, release_id: int, payload: dict) -> dict:
    seed_projects(db)
    item = db.scalar(
        select(Release).where(
            Release.id == release_id,
            Release.project_id == project_id,
            Release.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("release not found", status_code=404)
    item.release_name = payload.get("release_name", item.release_name)
    item.status = payload.get("status", item.status)
    item.description = payload.get("description", item.description)
    db.commit()
    db.refresh(item)
    return {
        "release_id": item.id,
        "project_id": item.project_id,
        "release_code": item.release_code,
        "release_name": item.release_name,
        "status": item.status,
    }


def update_project_module(db: Session, project_id: int, module_id: int, payload: dict) -> dict:
    seed_projects(db)
    item = db.scalar(
        select(Module).where(
            Module.id == module_id,
            Module.project_id == project_id,
            Module.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("module not found", status_code=404)
    parent_id = payload.get("parent_id", item.parent_id)
    if parent_id is not None and parent_id != item.parent_id:
        parent = db.scalar(
            select(Module.id).where(
                Module.id == parent_id,
                Module.project_id == project_id,
                Module.is_deleted.is_(False),
            )
        )
        if not parent:
            raise AppError("parent module not found", status_code=404)
    item.module_name = payload.get("module_name", item.module_name)
    item.parent_id = parent_id
    item.path = payload.get("path", item.path)
    item.sort_no = payload.get("sort_no", item.sort_no)
    item.status = payload.get("status", item.status)
    db.commit()
    db.refresh(item)
    return {
        "module_id": item.id,
        "project_id": item.project_id,
        "module_code": item.module_code,
        "module_name": item.module_name,
        "parent_id": item.parent_id,
        "status": item.status,
    }


def update_project_environment(db: Session, project_id: int, environment_id: int, payload: dict) -> dict:
    seed_projects(db)
    item = db.scalar(
        select(Environment).where(
            Environment.id == environment_id,
            Environment.project_id == project_id,
            Environment.is_deleted.is_(False),
        )
    )
    if not item:
        raise AppError("environment not found", status_code=404)
    item.env_name = payload.get("env_name", item.env_name)
    item.env_type = payload.get("env_type", item.env_type)
    item.base_url = payload.get("base_url", item.base_url)
    item.status = payload.get("status", item.status)
    db.commit()
    db.refresh(item)
    return {
        "environment_id": item.id,
        "project_id": item.project_id,
        "env_code": item.env_code,
        "env_name": item.env_name,
        "env_type": item.env_type,
        "status": item.status,
    }
