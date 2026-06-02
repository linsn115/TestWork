from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.mixins import AuditMixin


class Release(AuditMixin, Base):
    __tablename__ = "sys_release"
    __table_args__ = (UniqueConstraint("project_id", "release_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    release_code: Mapped[str] = mapped_column(String(64), nullable=False)
    release_name: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PLANNING", nullable=False)
    baseline_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[str | None] = mapped_column(String(512), nullable=True)


class Module(AuditMixin, Base):
    __tablename__ = "sys_module"
    __table_args__ = (UniqueConstraint("project_id", "module_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("sys_module.id"), nullable=True)
    module_code: Mapped[str] = mapped_column(String(64), nullable=False)
    module_name: Mapped[str] = mapped_column(String(128), nullable=False)
    path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    sort_no: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False)


class Environment(AuditMixin, Base):
    __tablename__ = "sys_environment"
    __table_args__ = (UniqueConstraint("project_id", "env_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    env_code: Mapped[str] = mapped_column(String(64), nullable=False)
    env_name: Mapped[str] = mapped_column(String(128), nullable=False)
    env_type: Mapped[str] = mapped_column(String(32), nullable=False)
    base_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    auth_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    runtime_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False)


class FileAsset(AuditMixin, Base):
    __tablename__ = "ops_file_asset"
    __table_args__ = (UniqueConstraint("object_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int | None] = mapped_column(ForeignKey("sys_project.id"), nullable=True)
    biz_type: Mapped[str] = mapped_column(String(32), nullable=False)
    biz_id: Mapped[int | None] = mapped_column(nullable=True)
    file_name: Mapped[str] = mapped_column(String(256), nullable=False)
    file_ext: Mapped[str | None] = mapped_column(String(32), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    object_key: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int | None] = mapped_column(nullable=True)
    sha256: Mapped[str | None] = mapped_column(String(128), nullable=True)


class AiGenerationRun(AuditMixin, Base):
    __tablename__ = "ops_ai_generation_run"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("sys_project.id"), nullable=False)
    biz_type: Mapped[str] = mapped_column(String(32), nullable=False)
    biz_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    trigger_user_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    model_provider: Mapped[str | None] = mapped_column(String(64), nullable=True)
    model_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prompt_template_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    input_summary: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    output_summary: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    error_message: Mapped[str | None] = mapped_column(String(1024), nullable=True)
