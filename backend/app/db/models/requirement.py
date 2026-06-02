from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class Requirement(AuditMixin, Base):
    __tablename__ = "req_requirement"
    __table_args__ = (UniqueConstraint("project_id", "requirement_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    module_id: Mapped[int | None] = mapped_column(nullable=True)
    source_type: Mapped[str] = mapped_column(String(32), default="MANUAL", nullable=False)
    source_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    requirement_code: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    current_version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    current_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("req_requirement_version.id", use_alter=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", nullable=False)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    latest_review_conclusion: Mapped[str | None] = mapped_column(String(32), nullable=True)

    project = relationship("Project")
    owner = relationship("User")
    versions = relationship(
        "RequirementVersion",
        back_populates="requirement",
        foreign_keys="RequirementVersion.requirement_id",
        cascade="all, delete-orphan",
    )
    current_version = relationship(
        "RequirementVersion",
        foreign_keys=[current_version_id],
        post_update=True,
    )


class RequirementVersion(AuditMixin, Base):
    __tablename__ = "req_requirement_version"
    __table_args__ = (UniqueConstraint("requirement_id", "version_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("req_requirement.id"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    release_id: Mapped[int | None] = mapped_column(nullable=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    acceptance_criteria: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_baseline: Mapped[bool] = mapped_column(default=False, nullable=False)
    review_status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)

    requirement = relationship(
        "Requirement",
        back_populates="versions",
        foreign_keys=[requirement_id],
    )
