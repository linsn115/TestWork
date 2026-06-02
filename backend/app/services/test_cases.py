from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.requirement import Requirement
from app.db.models.test_case import TestCase, TestCaseVersion
from app.db.models.test_point import TestPoint, TestPointVersion
from app.services.test_points import seed_test_points


def _serialize_test_case_version(version: TestCaseVersion) -> dict:
    return {
        "test_case_version_id": version.id,
        "test_case_id": version.test_case_id,
        "title": version.title,
        "framework_type": version.framework_type,
        "status": version.status,
        "test_point_version_id": version.test_point_version_id,
        "created_at": version.created_at.isoformat(),
        "updated_at": version.updated_at.isoformat(),
    }


def _require_test_case_entity(db: Session, test_case_id: int) -> TestCase:
    seed_test_cases(db)
    item = db.scalar(
        select(TestCase).where(TestCase.id == test_case_id, TestCase.is_deleted.is_(False))
    )
    if not item:
        raise AppError("test case not found", status_code=404)
    return item


def _build_test_case_detail(db: Session, item: TestCase) -> dict:
    current_version = db.scalar(
        select(TestCaseVersion).where(TestCaseVersion.id == item.current_version_id)
    )
    return {
        "test_case_id": item.id,
        "project_id": item.project_id,
        "requirement_id": item.requirement_id,
        "test_point_id": item.test_point_id,
        "current_version_id": item.current_version_id,
        "current_version_no": item.current_version_no,
        "title": current_version.title if current_version else None,
        "framework_type": current_version.framework_type if current_version else None,
        "status": item.status,
        "confirmation_status": item.confirmation_status,
        "automation_binding_status": item.automation_binding_status,
        "current_version": _serialize_test_case_version(current_version) if current_version else None,
    }


def seed_test_cases(db: Session) -> None:
    seed_test_points(db)
    exists = db.scalar(select(func.count(TestCase.id)).where(TestCase.is_deleted.is_(False)))
    if exists:
        return
    point = db.scalar(select(TestPoint).where(TestPoint.id == 1))
    point_version = db.scalar(select(TestPointVersion).where(TestPointVersion.id == point.current_version_id))
    item = TestCase(
        project_id=point.project_id,
        requirement_id=point.requirement_id,
        test_point_id=point.id,
        current_version_no=1,
        status="CONFIRMED",
        confirmation_status="CONFIRMED",
        automation_binding_status="BOUND",
    )
    db.add(item)
    db.flush()
    version = TestCaseVersion(
        test_case_id=item.id,
        version_no=1,
        test_point_version_id=point_version.id,
        title="Validate requirement import diff tagging",
        objective="Ensure a new version and impact markers are produced after import.",
        expected_results="A new requirement version is created with diff markers.",
        priority="P1",
        framework_type="API",
        status="CONFIRMED",
    )
    db.add(version)
    db.flush()
    item.current_version_id = version.id
    db.commit()


def list_test_cases(db: Session, requirement_id: int | None = None) -> list[dict]:
    seed_test_cases(db)
    stmt = select(TestCase).where(TestCase.is_deleted.is_(False)).order_by(TestCase.id)
    if requirement_id is not None:
        stmt = stmt.where(TestCase.requirement_id == requirement_id)
    items = db.scalars(stmt).all()
    return [
        TestCaseSummaryAdapter.from_entity(db, item)
        for item in items
    ]


class TestCaseSummaryAdapter:
    @staticmethod
    def from_entity(db: Session, item: TestCase) -> dict:
        current_version = db.scalar(
            select(TestCaseVersion).where(TestCaseVersion.id == item.current_version_id)
        )
        return {
            "test_case_id": item.id,
            "requirement_id": item.requirement_id,
            "title": current_version.title if current_version else "",
            "framework_type": current_version.framework_type if current_version else "",
            "status": item.status,
        }


def get_test_case(db: Session, test_case_id: int) -> dict:
    return _build_test_case_detail(db, _require_test_case_entity(db, test_case_id))


def list_test_case_versions(db: Session, test_case_id: int) -> list[dict]:
    _require_test_case_entity(db, test_case_id)
    versions = db.scalars(
        select(TestCaseVersion)
        .where(TestCaseVersion.test_case_id == test_case_id, TestCaseVersion.is_deleted.is_(False))
        .order_by(TestCaseVersion.version_no.desc())
    ).all()
    return [_serialize_test_case_version(item) for item in versions]


def generate_test_cases(db: Session, payload: dict) -> dict:
    seed_test_cases(db)
    point = db.scalar(
        select(TestPoint).where(
            TestPoint.id == payload["test_point_id"], TestPoint.is_deleted.is_(False)
        )
    )
    if not point:
        raise AppError("test point not found", status_code=404)
    point_version = db.scalar(
        select(TestPointVersion).where(
            TestPointVersion.id == payload["test_point_version_id"],
            TestPointVersion.test_point_id == point.id,
            TestPointVersion.is_deleted.is_(False),
        )
    )
    if not point_version:
        raise AppError("test point version not found", status_code=404)

    item = TestCase(
        project_id=payload["project_id"],
        requirement_id=payload["requirement_id"],
        test_point_id=payload["test_point_id"],
        current_version_no=1,
        status="PENDING_CONFIRM",
        confirmation_status="PENDING",
        automation_binding_status="UNBOUND",
    )
    db.add(item)
    db.flush()
    version = TestCaseVersion(
        test_case_id=item.id,
        version_no=1,
        test_point_version_id=payload["test_point_version_id"],
        title=f"{point_version.title} test case",
        objective=f"Cover {point_version.title}.",
        expected_results="The covered scenario executes successfully.",
        priority="P1",
        framework_type=payload.get("framework_type", "API"),
        status="PENDING_CONFIRM",
    )
    db.add(version)
    db.flush()
    item.current_version_id = version.id
    db.commit()
    return {"job_type": "AI_TEST_CASE_GENERATION", "status": "COMPLETED", "items": [_serialize_test_case_version(version)]}
