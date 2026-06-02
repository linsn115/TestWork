from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class TestCase(AuditMixin, Base):
    __tablename__ = "qa_test_case"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("req_requirement.id"), nullable=False)
    test_point_id: Mapped[int] = mapped_column(ForeignKey("qa_test_point.id"), nullable=False)
    current_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("qa_test_case_version.id", use_alter=True), nullable=True
    )
    current_version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING_CONFIRM", nullable=False)
    confirmation_status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False
    )
    automation_binding_status: Mapped[str] = mapped_column(
        String(32), default="UNBOUND", nullable=False
    )

    versions = relationship(
        "TestCaseVersion",
        back_populates="test_case",
        foreign_keys="TestCaseVersion.test_case_id",
        cascade="all, delete-orphan",
    )
    current_version = relationship(
        "TestCaseVersion",
        foreign_keys=[current_version_id],
        post_update=True,
    )


class TestCaseVersion(AuditMixin, Base):
    __tablename__ = "qa_test_case_version"
    __table_args__ = (UniqueConstraint("test_case_id", "version_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    test_case_id: Mapped[int] = mapped_column(ForeignKey("qa_test_case.id"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    test_point_version_id: Mapped[int] = mapped_column(
        ForeignKey("qa_test_point_version.id"), nullable=False
    )
    ai_run_id: Mapped[int | None] = mapped_column(nullable=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    objective: Mapped[str | None] = mapped_column(String(512), nullable=True)
    preconditions: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_results: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str | None] = mapped_column(String(32), nullable=True)
    framework_type: Mapped[str] = mapped_column(String(32), nullable=False)
    automation_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    automation_ref: Mapped[str | None] = mapped_column(String(512), nullable=True)
    inherited_from_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("qa_test_case_version.id", use_alter=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(32), default="PENDING_CONFIRM", nullable=False)
    deprecated_reason: Mapped[str | None] = mapped_column(String(512), nullable=True)

    test_case = relationship(
        "TestCase",
        back_populates="versions",
        foreign_keys=[test_case_id],
    )
