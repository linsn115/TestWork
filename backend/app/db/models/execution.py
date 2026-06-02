from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class ExecutionPlan(AuditMixin, Base):
    __tablename__ = "exec_plan"
    __table_args__ = (UniqueConstraint("project_id", "plan_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    plan_no: Mapped[str] = mapped_column(String(64), nullable=False)
    plan_name: Mapped[str] = mapped_column(String(256), nullable=False)
    scope_type: Mapped[str] = mapped_column(String(32), nullable=False)
    scope_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    environment_id: Mapped[int] = mapped_column(nullable=False)
    trigger_type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", nullable=False)
    framework_types: Mapped[str | None] = mapped_column(Text, nullable=True)


class ExecutionPlanCaseRel(AuditMixin, Base):
    __tablename__ = "exec_plan_case_rel"
    __table_args__ = (UniqueConstraint("plan_id", "test_case_version_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("exec_plan.id"), nullable=False)
    test_case_id: Mapped[int] = mapped_column(ForeignKey("qa_test_case.id"), nullable=False)
    test_case_version_id: Mapped[int] = mapped_column(
        ForeignKey("qa_test_case_version.id"), nullable=False
    )
    order_no: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enabled: Mapped[bool] = mapped_column(default=True, nullable=False)


class ExecutionJob(AuditMixin, Base):
    __tablename__ = "exec_job"
    __table_args__ = (UniqueConstraint("project_id", "job_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    plan_id: Mapped[int] = mapped_column(ForeignKey("exec_plan.id"), nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    job_no: Mapped[str] = mapped_column(String(64), nullable=False)
    trigger_source: Mapped[str] = mapped_column(String(32), nullable=False)
    framework_type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    summary_json: Mapped[str | None] = mapped_column(Text, nullable=True)
