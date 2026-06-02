from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class BugTicket(AuditMixin, Base):
    __tablename__ = "bug_ticket"
    __table_args__ = (UniqueConstraint("project_id", "bug_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("req_requirement.id"), nullable=False)
    test_case_id: Mapped[int | None] = mapped_column(ForeignKey("qa_test_case.id"), nullable=True)
    case_result_id: Mapped[int | None] = mapped_column(nullable=True)
    bug_no: Mapped[str] = mapped_column(String(64), nullable=False)
    external_system: Mapped[str | None] = mapped_column(String(32), nullable=True)
    external_bug_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    priority: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="NEW", nullable=False)
    external_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    dedup_key: Mapped[str | None] = mapped_column(String(256), nullable=True)
    assignee_id: Mapped[int | None] = mapped_column(nullable=True)
    verification_result: Mapped[str | None] = mapped_column(String(32), nullable=True)
    sync_status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
