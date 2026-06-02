from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.requirement import Requirement
from app.db.models.test_point import TestPoint, TestPointVersion
from app.services.requirements import get_requirement, get_requirement_version, seed_requirements


def _serialize_test_point_version(version: TestPointVersion) -> dict:
    return {
        "test_point_version_id": version.id,
        "test_point_id": version.test_point_id,
        "requirement_id": version.test_point.requirement_id,
        "requirement_version_id": version.requirement_version_id,
        "version_no": version.version_no,
        "title": version.title,
        "content": version.content,
        "coverage_type": version.coverage_type,
        "status": version.status,
        "source_type": version.source_type,
        "reason": version.reject_reason,
        "created_at": version.created_at.isoformat(),
        "updated_at": version.updated_at.isoformat(),
    }


def _require_test_point_entity(db: Session, test_point_id: int) -> TestPoint:
    seed_test_points(db)
    point = db.scalar(
        select(TestPoint).where(TestPoint.id == test_point_id, TestPoint.is_deleted.is_(False))
    )
    if not point:
        raise AppError("test point not found", status_code=404)
    return point


def _require_test_point_version_entity(db: Session, test_point_version_id: int) -> TestPointVersion:
    version = db.scalar(
        select(TestPointVersion).where(
            TestPointVersion.id == test_point_version_id, TestPointVersion.is_deleted.is_(False)
        )
    )
    if not version:
        raise AppError("test point version not found", status_code=404)
    return version


def _build_test_point_detail(db: Session, point: TestPoint) -> dict:
    versions_count = db.scalar(
        select(func.count(TestPointVersion.id)).where(
            TestPointVersion.test_point_id == point.id, TestPointVersion.is_deleted.is_(False)
        )
    )
    current_version = _require_test_point_version_entity(db, point.current_version_id)
    return {
        "test_point_id": point.id,
        "project_id": point.project_id,
        "requirement_id": point.requirement_id,
        "current_version_id": point.current_version_id,
        "current_version_no": point.current_version_no,
        "title": current_version.title,
        "coverage_type": current_version.coverage_type,
        "status": point.status,
        "confirmation_status": point.confirmation_status,
        "current_version": _serialize_test_point_version(current_version),
        "versions_count": versions_count or 0,
        "created_at": point.created_at.isoformat(),
        "updated_at": point.updated_at.isoformat(),
    }


def seed_test_points(db: Session) -> None:
    seed_requirements(db)
    has_points = db.scalar(select(func.count(TestPoint.id)).where(TestPoint.is_deleted.is_(False)))
    if has_points:
        return
    requirement = db.scalar(select(Requirement).where(Requirement.requirement_code == "REQ-ATP-001"))
    point = TestPoint(
        project_id=requirement.project_id,
        requirement_id=requirement.id,
        current_version_no=1,
        status="CONFIRMED",
        confirmation_status="CONFIRMED",
    )
    db.add(point)
    db.flush()
    version = TestPointVersion(
        test_point_id=point.id,
        version_no=1,
        requirement_version_id=requirement.current_version_id,
        source_type="AI",
        title="Verify version diff detection after requirement import",
        content="Imported requirements should create a new version with diff range markers.",
        coverage_type="FUNCTIONAL",
        status="CONFIRMED",
    )
    db.add(version)
    db.flush()
    point.current_version_id = version.id
    db.commit()


def list_test_points(db: Session, project_id: int | None = None, requirement_id: int | None = None) -> list[dict]:
    seed_test_points(db)
    stmt = select(TestPoint).where(TestPoint.is_deleted.is_(False)).order_by(TestPoint.id)
    if project_id is not None:
        stmt = stmt.where(TestPoint.project_id == project_id)
    if requirement_id is not None:
        stmt = stmt.where(TestPoint.requirement_id == requirement_id)
    points = db.scalars(stmt).all()
    return [
        {
            "test_point_id": item.id,
            "requirement_id": item.requirement_id,
            "title": _require_test_point_version_entity(db, item.current_version_id).title,
            "coverage_type": _require_test_point_version_entity(db, item.current_version_id).coverage_type,
            "status": item.status,
        }
        for item in points
    ]


def get_test_point(db: Session, test_point_id: int) -> dict:
    return _build_test_point_detail(db, _require_test_point_entity(db, test_point_id))


def list_test_point_versions(db: Session, test_point_id: int) -> list[dict]:
    _require_test_point_entity(db, test_point_id)
    versions = db.scalars(
        select(TestPointVersion)
        .where(TestPointVersion.test_point_id == test_point_id, TestPointVersion.is_deleted.is_(False))
        .order_by(TestPointVersion.version_no.desc())
    ).all()
    return [_serialize_test_point_version(item) for item in versions]


def create_generated_test_points(db: Session, payload: dict) -> dict:
    seed_test_points(db)
    requirement = get_requirement(db, payload["requirement_id"])
    get_requirement_version(db, payload["requirement_id"], payload["requirement_version_id"])
    titles = [
        f"{requirement['title']} - functional coverage",
        f"{requirement['title']} - exception handling",
    ]
    created_items: list[dict] = []
    for title in titles:
        point = TestPoint(
            project_id=payload["project_id"],
            requirement_id=payload["requirement_id"],
            current_version_no=1,
            status="PENDING_CONFIRM",
            confirmation_status="PENDING",
        )
        db.add(point)
        db.flush()
        version = TestPointVersion(
            test_point_id=point.id,
            version_no=1,
            requirement_version_id=payload["requirement_version_id"],
            source_type="AI",
            title=title,
            content=(
                f"AI generated from {requirement['requirement_code']} "
                f"for requirement version {payload['requirement_version_id']}."
            ),
            coverage_type="FUNCTIONAL",
            status="PENDING_CONFIRM",
        )
        db.add(version)
        db.flush()
        point.current_version_id = version.id
        created_items.append(_serialize_test_point_version(version))
    db.commit()
    return {"job_type": "AI_TEST_POINT_GENERATION", "status": "COMPLETED", "items": created_items}


def confirm_test_points(db: Session, test_point_version_ids: list[int], action: str, reason: str | None) -> list[dict]:
    seed_test_points(db)
    if not test_point_version_ids:
        raise AppError("test point version ids are required", status_code=400)

    status_map = {
        "CONFIRM": ("CONFIRMED", "CONFIRMED"),
        "REJECT": ("REJECTED", "REJECTED"),
        "MARK_INVALID": ("INVALID", "INVALID"),
    }
    if action not in status_map:
        raise AppError("invalid action", status_code=400)

    point_status, version_status = status_map[action]
    updated_items: list[dict] = []
    for version_id in test_point_version_ids:
        version = _require_test_point_version_entity(db, version_id)
        point = _require_test_point_entity(db, version.test_point_id)
        version.status = version_status
        version.reject_reason = reason
        point.status = point_status
        point.confirmation_status = point_status
        updated_items.append(_serialize_test_point_version(version))
    db.commit()
    return updated_items
