from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class ReportRecord(AuditMixin, Base):
    __tablename__ = "report_record"
    __table_args__ = (UniqueConstraint("project_id", "report_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    report_no: Mapped[str] = mapped_column(String(64), nullable=False)
    report_type: Mapped[str] = mapped_column(String(32), nullable=False)
    scope_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    publish_status: Mapped[str] = mapped_column(
        String(32), default="PENDING_CONFIRM", nullable=False
    )
    risk_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    conclusion_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
