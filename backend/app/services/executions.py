from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.execution import ExecutionJob, ExecutionPlan, ExecutionPlanCaseRel
from app.db.models.test_case import TestCaseVersion
from app.services.test_cases import seed_test_cases


def seed_execution_data(db: Session) -> None:
    seed_test_cases(db)
    exists = db.scalar(select(func.count(ExecutionPlan.id)).where(ExecutionPlan.is_deleted.is_(False)))
    if exists:
        return
    version = db.scalar(select(TestCaseVersion).where(TestCaseVersion.id == 1))
    plan = ExecutionPlan(
        project_id=1,
        release_id=3001,
        plan_no="PLAN-ATP-0001",
        plan_name="Release 1.0 regression",
        scope_type="REQUIREMENT",
        scope_ref="REQ-ATP-001",
        environment_id=4001,
        trigger_type="SCHEDULED",
        status="PUBLISHED",
        framework_types='["API"]',
    )
    db.add(plan)
    db.flush()
    db.add(
        ExecutionPlanCaseRel(
            plan_id=plan.id,
            test_case_id=version.test_case_id,
            test_case_version_id=version.id,
            order_no=1,
            enabled=True,
        )
    )
    job = ExecutionJob(
        project_id=1,
        plan_id=plan.id,
        release_id=3001,
        job_no="JOB-ATP-0001",
        trigger_source="MANUAL",
        framework_type="API",
        status="RUNNING",
        retry_count=0,
        summary_json='{"passed":0,"failed":0}',
    )
    db.add(job)
    db.commit()


def list_execution_plans(
    db: Session,
    project_id: int | None = None,
    release_id: int | None = None,
    status: str | None = None,
) -> list[dict]:
    seed_execution_data(db)
    stmt = select(ExecutionPlan).where(ExecutionPlan.is_deleted.is_(False)).order_by(ExecutionPlan.id)
    if project_id is not None:
        stmt = stmt.where(ExecutionPlan.project_id == project_id)
    if release_id is not None:
        stmt = stmt.where(ExecutionPlan.release_id == release_id)
    if status is not None:
        stmt = stmt.where(ExecutionPlan.status == status)
    items = db.scalars(stmt).all()
    return [
        {
            "execution_plan_id": item.id,
            "plan_name": item.plan_name,
            "status": item.status,
            "trigger_type": item.trigger_type,
            "environment_id": item.environment_id,
        }
        for item in items
    ]


def get_execution_plan(db: Session, execution_plan_id: int) -> dict:
    seed_execution_data(db)
    item = db.scalar(
        select(ExecutionPlan).where(
            ExecutionPlan.id == execution_plan_id, ExecutionPlan.is_deleted.is_(False)
        )
    )
    if not item:
        raise AppError("execution plan not found", status_code=404)
    linked_case_version_ids = db.scalars(
        select(ExecutionPlanCaseRel.test_case_version_id).where(
            ExecutionPlanCaseRel.plan_id == item.id, ExecutionPlanCaseRel.is_deleted.is_(False)
        )
    ).all()
    framework_types = [value.strip().strip("'\"") for value in (item.framework_types or "[]").strip("[]").split(",") if value.strip()]
    return {
        "execution_plan_id": item.id,
        "project_id": item.project_id,
        "release_id": item.release_id,
        "plan_no": item.plan_no,
        "plan_name": item.plan_name,
        "scope_type": item.scope_type,
        "scope_ref": item.scope_ref,
        "environment_id": item.environment_id,
        "trigger_type": item.trigger_type,
        "status": item.status,
        "framework_types": framework_types,
        "linked_case_version_ids": linked_case_version_ids,
    }


def create_execution_plan(db: Session, payload: dict) -> dict:
    seed_execution_data(db)
    case_version_ids = payload.get("test_case_version_ids", [])
    if not case_version_ids:
        raise AppError("test case version ids are required", status_code=400)
    sequence = (db.scalar(select(func.count(ExecutionPlan.id))) or 0) + 1
    plan = ExecutionPlan(
        project_id=payload["project_id"],
        release_id=payload.get("release_id"),
        plan_no=f"PLAN-{payload['project_id']}-{sequence:04d}",
        plan_name=payload["plan_name"],
        scope_type=payload["scope_type"],
        scope_ref=payload.get("scope_ref"),
        environment_id=payload["environment_id"],
        trigger_type=payload["trigger_type"],
        status="DRAFT",
        framework_types=str(payload.get("framework_types", ["API"])),
    )
    db.add(plan)
    db.flush()
    for index, version_id in enumerate(case_version_ids, start=1):
        version = db.scalar(select(TestCaseVersion).where(TestCaseVersion.id == version_id))
        if not version:
            raise AppError("test case version not found", status_code=404)
        db.add(
            ExecutionPlanCaseRel(
                plan_id=plan.id,
                test_case_id=version.test_case_id,
                test_case_version_id=version.id,
                order_no=index,
                enabled=True,
            )
        )
    db.commit()
    return {
        "execution_plan_id": plan.id,
        "plan_name": plan.plan_name,
        "status": plan.status,
        "trigger_type": plan.trigger_type,
        "environment_id": plan.environment_id,
    }


def list_execution_jobs(
    db: Session,
    project_id: int | None = None,
    execution_plan_id: int | None = None,
    status: str | None = None,
) -> list[dict]:
    seed_execution_data(db)
    stmt = select(ExecutionJob).where(ExecutionJob.is_deleted.is_(False)).order_by(ExecutionJob.id)
    if project_id is not None:
        stmt = stmt.where(ExecutionJob.project_id == project_id)
    if execution_plan_id is not None:
        stmt = stmt.where(ExecutionJob.plan_id == execution_plan_id)
    if status is not None:
        stmt = stmt.where(ExecutionJob.status == status)
    items = db.scalars(stmt).all()
    return [
        {
            "execution_job_id": item.id,
            "execution_plan_id": item.plan_id,
            "status": item.status,
            "framework_type": item.framework_type,
            "trigger_source": item.trigger_source,
        }
        for item in items
    ]


def get_execution_job(db: Session, execution_job_id: int) -> dict:
    seed_execution_data(db)
    item = db.scalar(
        select(ExecutionJob).where(
            ExecutionJob.id == execution_job_id, ExecutionJob.is_deleted.is_(False)
        )
    )
    if not item:
        raise AppError("execution job not found", status_code=404)
    return {
        "execution_job_id": item.id,
        "project_id": item.project_id,
        "execution_plan_id": item.plan_id,
        "release_id": item.release_id,
        "job_no": item.job_no,
        "status": item.status,
        "framework_type": item.framework_type,
        "trigger_source": item.trigger_source,
        "retry_count": item.retry_count,
        "summary_json": item.summary_json,
    }


def create_execution_job(db: Session, payload: dict) -> dict:
    seed_execution_data(db)
    plan = db.scalar(
        select(ExecutionPlan).where(
            ExecutionPlan.id == payload["execution_plan_id"], ExecutionPlan.is_deleted.is_(False)
        )
    )
    if not plan:
        raise AppError("execution plan not found", status_code=404)
    sequence = (db.scalar(select(func.count(ExecutionJob.id))) or 0) + 1
    job = ExecutionJob(
        project_id=payload["project_id"],
        plan_id=payload["execution_plan_id"],
        release_id=payload.get("release_id"),
        job_no=f"JOB-{payload['project_id']}-{sequence:04d}",
        trigger_source=payload["trigger_source"],
        framework_type=payload["framework_type"],
        status="PENDING",
        retry_count=0,
        summary_json='{"queued":1}',
    )
    db.add(job)
    db.commit()
    return {
        "execution_job_id": job.id,
        "execution_plan_id": job.plan_id,
        "status": job.status,
        "framework_type": job.framework_type,
        "trigger_source": job.trigger_source,
    }
