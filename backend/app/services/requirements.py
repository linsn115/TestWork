from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.context import Module, Release
from app.db.models.project import Project
from app.db.models.requirement import Requirement, RequirementVersion
from app.db.models.review import ReviewTask
from app.db.models.test_case import TestCase, TestCaseVersion
from app.db.models.test_point import TestPoint
from app.db.models.test_point import TestPointVersion
from app.services.projects import seed_projects
from app.services.users import require_user


def _requirement_relation_counts(db: Session, requirement_id: int) -> dict:
    return {
        "test_points": db.scalar(
            select(func.count(TestPoint.id)).where(
                TestPoint.requirement_id == requirement_id, TestPoint.is_deleted.is_(False)
            )
        )
        or 0,
        "test_cases": 0,
        "execution_plans": 0,
        "bugs": 0,
        "reports": 0,
    }


def _require_requirement_entity(db: Session, requirement_id: int) -> Requirement:
    seed_requirements(db)
    requirement = db.scalar(
        select(Requirement).where(
            Requirement.id == requirement_id, Requirement.is_deleted.is_(False)
        )
    )
    if not requirement:
        raise AppError("requirement not found", status_code=404)
    return requirement


def _require_requirement_version_entity(
    db: Session, requirement_id: int, requirement_version_id: int
) -> RequirementVersion:
    version = db.scalar(
        select(RequirementVersion).where(
            RequirementVersion.id == requirement_version_id,
            RequirementVersion.requirement_id == requirement_id,
            RequirementVersion.is_deleted.is_(False),
        )
    )
    if not version:
        raise AppError("requirement version not found", status_code=404)
    return version


def _serialize_requirement_version(version: RequirementVersion) -> dict:
    return {
        "requirement_version_id": version.id,
        "requirement_id": version.requirement_id,
        "project_id": version.requirement.project_id,
        "version_no": version.version_no,
        "title": version.title,
        "content": version.content,
        "acceptance_criteria": version.acceptance_criteria,
        "priority": version.priority,
        "review_status": version.review_status,
        "is_baseline": version.is_baseline,
        "created_at": version.created_at.isoformat(),
        "updated_at": version.updated_at.isoformat(),
    }


def _build_requirement_detail(db: Session, requirement: Requirement) -> dict:
    current_version = _require_requirement_version_entity(db, requirement.id, requirement.current_version_id)
    versions_count = db.scalar(
        select(func.count(RequirementVersion.id)).where(
            RequirementVersion.requirement_id == requirement.id,
            RequirementVersion.is_deleted.is_(False),
        )
    )
    return {
        "requirement_id": requirement.id,
        "project_id": requirement.project_id,
        "release_id": requirement.release_id,
        "module_id": requirement.module_id,
        "requirement_code": requirement.requirement_code,
        "title": requirement.title,
        "status": requirement.status,
        "owner_id": requirement.owner_id,
        "current_version_no": requirement.current_version_no,
        "current_version_id": requirement.current_version_id,
        "current_version": _serialize_requirement_version(current_version),
        "versions_count": versions_count or 0,
        "relations": _requirement_relation_counts(db, requirement.id),
        "created_at": requirement.created_at.isoformat(),
        "updated_at": requirement.updated_at.isoformat(),
    }


def seed_requirements(db: Session) -> None:
    seed_projects(db)
    has_requirement = db.scalar(
        select(func.count(Requirement.id)).where(Requirement.is_deleted.is_(False))
    )
    if has_requirement:
        return

    project = db.scalar(select(Project).where(Project.project_code == "ATP"))
    if not project:
        raise AppError("seed project not found", status_code=500)
    release = db.scalar(
        select(Release).where(Release.project_id == project.id, Release.is_deleted.is_(False))
    )
    module = db.scalar(
        select(Module).where(Module.project_id == project.id, Module.is_deleted.is_(False))
    )
    if not release or not module:
        raise AppError("seed project resources not found", status_code=500)

    requirement = Requirement(
        project_id=project.id,
        release_id=release.id,
        module_id=module.id,
        source_type="MANUAL",
        requirement_code="REQ-ATP-001",
        title="Support requirement document management",
        status="CONFIRMED",
        owner_id=project.owner_id,
        latest_review_conclusion="PASS",
    )
    db.add(requirement)
    db.flush()
    version = RequirementVersion(
        requirement_id=requirement.id,
        version_no=1,
        release_id=release.id,
        title="Support requirement document management",
        content="Support manual entry, import, version tracking, and linked asset tracing.",
        acceptance_criteria="Support version diff analysis and requirement baseline publishing.",
        priority="P1",
        is_baseline=True,
        review_status="APPROVED",
    )
    db.add(version)
    db.flush()
    requirement.current_version_no = 1
    requirement.current_version_id = version.id
    db.commit()


def list_requirements(db: Session, project_id: int | None = None, status: str | None = None) -> list[dict]:
    seed_requirements(db)
    stmt = select(Requirement).where(Requirement.is_deleted.is_(False)).order_by(Requirement.id)
    if project_id is not None:
        stmt = stmt.where(Requirement.project_id == project_id)
    if status is not None:
        stmt = stmt.where(Requirement.status == status)
    items = db.scalars(stmt).all()
    return [
        {
            "requirement_id": item.id,
            "requirement_code": item.requirement_code,
            "title": item.title,
            "status": item.status,
            "current_version_no": item.current_version_no,
            "release_id": item.release_id,
        }
        for item in items
    ]


def get_requirement(db: Session, requirement_id: int) -> dict:
    return _build_requirement_detail(db, _require_requirement_entity(db, requirement_id))


def get_requirement_drilldown(db: Session, requirement_id: int) -> dict:
    requirement = _require_requirement_entity(db, requirement_id)
    detail = _build_requirement_detail(db, requirement)

    reviews = db.scalars(
        select(ReviewTask)
        .where(ReviewTask.requirement_id == requirement_id, ReviewTask.is_deleted.is_(False))
        .order_by(ReviewTask.id)
    ).all()
    test_points = db.scalars(
        select(TestPoint)
        .where(TestPoint.requirement_id == requirement_id, TestPoint.is_deleted.is_(False))
        .order_by(TestPoint.id)
    ).all()
    test_cases = db.scalars(
        select(TestCase)
        .where(TestCase.requirement_id == requirement_id, TestCase.is_deleted.is_(False))
        .order_by(TestCase.id)
    ).all()

    return {
        **detail,
        "reviews": [
            {
                "review_task_id": item.id,
                "title": item.title,
                "status": item.status,
                "conclusion": item.conclusion,
            }
            for item in reviews
        ],
        "test_points": [
            {
                "test_point_id": item.id,
                "title": db.scalar(
                    select(TestPointVersion.title).where(TestPointVersion.id == item.current_version_id)
                )
                or "",
                "status": item.status,
                "coverage_type": db.scalar(
                    select(TestPointVersion.coverage_type).where(TestPointVersion.id == item.current_version_id)
                )
                or "",
            }
            for item in test_points
        ],
        "test_cases": [
            {
                "test_case_id": item.id,
                "title": db.scalar(
                    select(TestCaseVersion.title).where(TestCaseVersion.id == item.current_version_id)
                )
                or "",
                "status": item.status,
                "framework_type": db.scalar(
                    select(TestCaseVersion.framework_type).where(TestCaseVersion.id == item.current_version_id)
                )
                or "",
            }
            for item in test_cases
        ],
    }


def list_requirement_versions(db: Session, requirement_id: int) -> list[dict]:
    _require_requirement_entity(db, requirement_id)
    versions = db.scalars(
        select(RequirementVersion)
        .where(
            RequirementVersion.requirement_id == requirement_id,
            RequirementVersion.is_deleted.is_(False),
        )
        .order_by(RequirementVersion.version_no.desc())
    ).all()
    return [
        {
            "requirement_version_id": item.id,
            "requirement_id": item.requirement_id,
            "version_no": item.version_no,
            "review_status": item.review_status,
            "is_baseline": item.is_baseline,
        }
        for item in versions
    ]


def get_requirement_version(db: Session, requirement_id: int, requirement_version_id: int) -> dict:
    version = _require_requirement_version_entity(db, requirement_id, requirement_version_id)
    return _serialize_requirement_version(version)


def create_requirement(db: Session, payload: dict) -> dict:
    seed_requirements(db)
    require_user(db, payload["owner_id"], "owner not found")
    project = db.scalar(
        select(Project).where(Project.id == payload["project_id"], Project.is_deleted.is_(False))
    )
    if not project:
        raise AppError("project not found", status_code=404)
    if payload.get("release_id") is not None:
        release = db.scalar(
            select(Release.id).where(
                Release.id == payload["release_id"],
                Release.project_id == payload["project_id"],
                Release.is_deleted.is_(False),
            )
        )
        if not release:
            raise AppError("release not found", status_code=404)
    if payload.get("module_id") is not None:
        module = db.scalar(
            select(Module.id).where(
                Module.id == payload["module_id"],
                Module.project_id == payload["project_id"],
                Module.is_deleted.is_(False),
            )
        )
        if not module:
            raise AppError("module not found", status_code=404)
    normalized_code = payload["requirement_code"].strip().upper()
    exists = db.scalar(
        select(Requirement.id).where(
            Requirement.project_id == payload["project_id"],
            Requirement.requirement_code == normalized_code,
            Requirement.is_deleted.is_(False),
        )
    )
    if exists:
        raise AppError("requirement code already exists in project", status_code=409)

    requirement = Requirement(
        project_id=payload["project_id"],
        release_id=payload.get("release_id"),
        module_id=payload.get("module_id"),
        source_type="MANUAL",
        requirement_code=normalized_code,
        title=payload["title"],
        status="DRAFT",
        owner_id=payload["owner_id"],
    )
    db.add(requirement)
    db.flush()
    version = RequirementVersion(
        requirement_id=requirement.id,
        version_no=1,
        release_id=payload.get("release_id"),
        title=payload["title"],
        content=payload["content"],
        acceptance_criteria=payload.get("acceptance_criteria"),
        priority=payload.get("priority"),
        is_baseline=False,
        review_status="DRAFT",
    )
    db.add(version)
    db.flush()
    requirement.current_version_no = 1
    requirement.current_version_id = version.id
    db.commit()
    db.refresh(requirement)
    return _build_requirement_detail(db, requirement)


def update_requirement(db: Session, requirement_id: int, payload: dict) -> dict:
    requirement = _require_requirement_entity(db, requirement_id)
    version_no = requirement.current_version_no + 1
    requirement.title = payload.get("title", requirement.title)
    requirement.status = "CHANGED" if requirement.status in {"CONFIRMED", "PENDING_REVIEW"} else "DRAFT"
    version = RequirementVersion(
        requirement_id=requirement.id,
        version_no=version_no,
        release_id=requirement.release_id,
        title=requirement.title,
        content=payload["content"],
        acceptance_criteria=payload.get("acceptance_criteria"),
        priority=payload.get("priority"),
        is_baseline=False,
        review_status="DRAFT",
    )
    db.add(version)
    db.flush()
    requirement.current_version_no = version_no
    requirement.current_version_id = version.id
    db.commit()
    db.refresh(requirement)
    return _build_requirement_detail(db, requirement)


def publish_baseline(db: Session, requirement_id: int, requirement_version_id: int) -> dict:
    requirement = _require_requirement_entity(db, requirement_id)
    version = _require_requirement_version_entity(db, requirement_id, requirement_version_id)
    versions = db.scalars(
        select(RequirementVersion).where(
            RequirementVersion.requirement_id == requirement_id,
            RequirementVersion.is_deleted.is_(False),
        )
    ).all()
    for item in versions:
        item.is_baseline = item.id == requirement_version_id
    version.review_status = "PENDING_REVIEW"
    requirement.status = "PENDING_REVIEW"
    db.commit()
    return _serialize_requirement_version(version)


def requirement_relations(db: Session, requirement_id: int) -> dict:
    _require_requirement_entity(db, requirement_id)
    return _requirement_relation_counts(db, requirement_id)


def set_requirement_review_state(
    db: Session, requirement_id: int, requirement_version_id: int, review_state: str
) -> dict:
    requirement = _require_requirement_entity(db, requirement_id)
    version = _require_requirement_version_entity(db, requirement_id, requirement_version_id)
    state_mapping = {
        "IN_REVIEW": ("PENDING_REVIEW", "IN_REVIEW"),
        "APPROVED": ("CONFIRMED", "APPROVED"),
        "REJECTED": ("CHANGED", "REJECTED"),
    }
    if review_state not in state_mapping:
        raise AppError("invalid review state", status_code=400)
    requirement_status, version_status = state_mapping[review_state]
    requirement.status = requirement_status
    requirement.latest_review_conclusion = "PASS" if review_state == "APPROVED" else "REJECT"
    version.review_status = version_status
    db.commit()
    db.refresh(requirement)
    return _build_requirement_detail(db, requirement)
