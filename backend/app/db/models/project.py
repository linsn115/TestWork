from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class Project(AuditMixin, Base):
    __tablename__ = "sys_project"
    __table_args__ = (UniqueConstraint("project_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    project_name: Mapped[str] = mapped_column(String(128), nullable=False)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="PLANNING", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    owner = relationship("User")
