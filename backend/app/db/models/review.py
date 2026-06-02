from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class ReviewTask(AuditMixin, Base):
    __tablename__ = "review_task"
    __table_args__ = (UniqueConstraint("project_id", "task_no"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("req_requirement.id"), nullable=False)
    requirement_version_id: Mapped[int] = mapped_column(
        ForeignKey("req_requirement_version.id"), nullable=False
    )
    task_no: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    conclusion: Mapped[str | None] = mapped_column(String(32), nullable=True)
    deadline_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    participants = relationship("ReviewParticipant", cascade="all, delete-orphan")
    comments = relationship("ReviewComment", cascade="all, delete-orphan")
    issues = relationship("ReviewIssue", cascade="all, delete-orphan")


class ReviewParticipant(AuditMixin, Base):
    __tablename__ = "review_participant"
    __table_args__ = (UniqueConstraint("review_task_id", "user_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    review_task_id: Mapped[int] = mapped_column(ForeignKey("review_task.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("sys_user.id"), nullable=False)
    role_type: Mapped[str] = mapped_column(String(32), default="REVIEWER", nullable=False)
    response_status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)


class ReviewComment(AuditMixin, Base):
    __tablename__ = "review_comment"

    id: Mapped[int] = mapped_column(primary_key=True)
    review_task_id: Mapped[int] = mapped_column(ForeignKey("review_task.id"), nullable=False)
    requirement_version_id: Mapped[int] = mapped_column(
        ForeignKey("req_requirement_version.id"), nullable=False
    )
    anchor_type: Mapped[str] = mapped_column(String(32), nullable=False)
    anchor_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    comment_type: Mapped[str] = mapped_column(String(32), default="NORMAL", nullable=False)
    replied_comment_id: Mapped[int | None] = mapped_column(
        ForeignKey("review_comment.id", use_alter=True), nullable=True
    )


class ReviewIssue(AuditMixin, Base):
    __tablename__ = "review_issue"

    id: Mapped[int] = mapped_column(primary_key=True)
    review_task_id: Mapped[int] = mapped_column(ForeignKey("review_task.id"), nullable=False)
    issue_type: Mapped[str] = mapped_column(String(32), nullable=False)
    severity: Mapped[str | None] = mapped_column(String(32), nullable=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="OPEN", nullable=False)
    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)
