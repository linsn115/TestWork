from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.report import ReportRecord
from app.services.bugs import seed_bugs


def seed_reports(db: Session) -> None:
    seed_bugs(db)
    exists = db.scalar(select(func.count(ReportRecord.id)).where(ReportRecord.is_deleted.is_(False)))
    if exists:
        return
    report = ReportRecord(
        project_id=1,
        release_id=3001,
        report_no="RPT-ATP-0001",
        report_type="RELEASE",
        scope_ref="1.0.0",
        version_no=1,
        publish_status="PUBLISHED",
        risk_summary="One unresolved major risk remains in the import path.",
        ai_summary="Coverage is acceptable, but import diff confidence needs improvement.",
        conclusion_level="MEDIUM_RISK",
    )
    db.add(report)
    db.commit()


def list_reports(
    db: Session,
    project_id: int | None = None,
    release_id: int | None = None,
    publish_status: str | None = None,
) -> list[dict]:
    seed_reports(db)
    stmt = select(ReportRecord).where(ReportRecord.is_deleted.is_(False)).order_by(ReportRecord.id)
    if project_id is not None:
        stmt = stmt.where(ReportRecord.project_id == project_id)
    if release_id is not None:
        stmt = stmt.where(ReportRecord.release_id == release_id)
    if publish_status is not None:
        stmt = stmt.where(ReportRecord.publish_status == publish_status)
    items = db.scalars(stmt).all()
    return [
        {
            "report_id": item.id,
            "report_no": item.report_no,
            "report_type": item.report_type,
            "publish_status": item.publish_status,
            "conclusion_level": item.conclusion_level,
        }
        for item in items
    ]


def get_report(db: Session, report_id: int) -> dict:
    seed_reports(db)
    item = db.scalar(
        select(ReportRecord).where(ReportRecord.id == report_id, ReportRecord.is_deleted.is_(False))
    )
    if not item:
        raise AppError("report not found", status_code=404)
    return {
        "report_id": item.id,
        "project_id": item.project_id,
        "release_id": item.release_id,
        "report_no": item.report_no,
        "report_type": item.report_type,
        "scope_ref": item.scope_ref,
        "version_no": item.version_no,
        "publish_status": item.publish_status,
        "risk_summary": item.risk_summary,
        "ai_summary": item.ai_summary,
        "conclusion_level": item.conclusion_level,
    }


def generate_report(db: Session, payload: dict) -> dict:
    seed_reports(db)
    sequence = (db.scalar(select(func.count(ReportRecord.id))) or 0) + 1
    report = ReportRecord(
        project_id=payload["project_id"],
        release_id=payload.get("release_id"),
        report_no=f"RPT-{payload['project_id']}-{sequence:04d}",
        report_type=payload["report_type"],
        scope_ref=payload.get("scope_ref"),
        version_no=1,
        publish_status="PENDING_CONFIRM",
        risk_summary="Generated report pending manual confirmation.",
        ai_summary="AI summary generated for review.",
        conclusion_level=payload.get("conclusion_level"),
    )
    db.add(report)
    db.commit()
    return {
        "report_id": report.id,
        "report_no": report.report_no,
        "publish_status": report.publish_status,
        "conclusion_level": report.conclusion_level,
    }
