from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class TestPoint(AuditMixin, Base):
    __tablename__ = "qa_test_point"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("req_requirement.id"), nullable=False)
    current_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("qa_test_point_version.id", use_alter=True), nullable=True
    )
    current_version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING_CONFIRM", nullable=False)
    confirmation_status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False
    )
    risk_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    priority: Mapped[str | None] = mapped_column(String(32), nullable=True)

    versions = relationship(
        "TestPointVersion",
        back_populates="test_point",
        foreign_keys="TestPointVersion.test_point_id",
        cascade="all, delete-orphan",
    )
    current_version = relationship(
        "TestPointVersion",
        foreign_keys=[current_version_id],
        post_update=True,
    )


class TestPointVersion(AuditMixin, Base):
    __tablename__ = "qa_test_point_version"
    __table_args__ = (UniqueConstraint("test_point_id", "version_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    test_point_id: Mapped[int] = mapped_column(ForeignKey("qa_test_point.id"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    requirement_version_id: Mapped[int] = mapped_column(
        ForeignKey("req_requirement_version.id"), nullable=False
    )
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)
    ai_run_id: Mapped[int | None] = mapped_column(nullable=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    coverage_type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING_CONFIRM", nullable=False)
    reject_reason: Mapped[str | None] = mapped_column(String(512), nullable=True)

    test_point = relationship(
        "TestPoint",
        back_populates="versions",
        foreign_keys=[test_point_id],
    )
