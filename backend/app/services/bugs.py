from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.bug import BugTicket
from app.db.models.requirement import Requirement
from app.services.executions import seed_execution_data


def seed_bugs(db: Session) -> None:
    seed_execution_data(db)
    exists = db.scalar(select(func.count(BugTicket.id)).where(BugTicket.is_deleted.is_(False)))
    if exists:
        return
    requirement = db.scalar(select(Requirement).where(Requirement.id == 1))
    bug = BugTicket(
        project_id=requirement.project_id,
        release_id=3001,
        requirement_id=requirement.id,
        test_case_id=1,
        bug_no="BUG-ATP-0001",
        external_system="JIRA",
        title="Requirement import diff markers missing",
        description="After import, the new version is created but diff markers are absent.",
        severity="MAJOR",
        priority="P1",
        status="NEW",
        sync_status="PENDING",
    )
    db.add(bug)
    db.commit()


def list_bugs(
    db: Session,
    project_id: int | None = None,
    requirement_id: int | None = None,
    status: str | None = None,
) -> list[dict]:
    seed_bugs(db)
    stmt = select(BugTicket).where(BugTicket.is_deleted.is_(False)).order_by(BugTicket.id)
    if project_id is not None:
        stmt = stmt.where(BugTicket.project_id == project_id)
    if requirement_id is not None:
        stmt = stmt.where(BugTicket.requirement_id == requirement_id)
    if status is not None:
        stmt = stmt.where(BugTicket.status == status)
    items = db.scalars(stmt).all()
    return [
        {
            "bug_id": item.id,
            "bug_no": item.bug_no,
            "title": item.title,
            "severity": item.severity,
            "status": item.status,
            "external_system": item.external_system,
        }
        for item in items
    ]


def get_bug(db: Session, bug_id: int) -> dict:
    seed_bugs(db)
    item = db.scalar(
        select(BugTicket).where(BugTicket.id == bug_id, BugTicket.is_deleted.is_(False))
    )
    if not item:
        raise AppError("bug not found", status_code=404)
    return {
        "bug_id": item.id,
        "project_id": item.project_id,
        "requirement_id": item.requirement_id,
        "test_case_id": item.test_case_id,
        "bug_no": item.bug_no,
        "title": item.title,
        "description": item.description,
        "severity": item.severity,
        "priority": item.priority,
        "status": item.status,
        "external_system": item.external_system,
        "sync_status": item.sync_status,
    }


def auto_create_bug(db: Session, payload: dict) -> dict:
    seed_bugs(db)
    requirement = db.scalar(
        select(Requirement).where(
            Requirement.id == payload["requirement_id"], Requirement.is_deleted.is_(False)
        )
    )
    if not requirement:
        raise AppError("requirement not found", status_code=404)
    sequence = (db.scalar(select(func.count(BugTicket.id))) or 0) + 1
    bug = BugTicket(
        project_id=payload["project_id"],
        release_id=3001,
        requirement_id=payload["requirement_id"],
        test_case_id=payload.get("test_case_id"),
        bug_no=f"BUG-{payload['project_id']}-{sequence:04d}",
        external_system=payload.get("external_system"),
        title=payload["title"],
        description=payload.get("description"),
        severity=payload["severity"],
        priority="P1",
        status="NEW",
        sync_status="PENDING",
    )
    db.add(bug)
    db.commit()
    return {
        "bug_id": bug.id,
        "bug_no": bug.bug_no,
        "status": bug.status,
        "external_system": bug.external_system,
    }
