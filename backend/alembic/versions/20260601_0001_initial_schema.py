"""initial schema

Revision ID: 20260601_0001
Revises:
Create Date: 2026-06-01 00:00:00
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "20260601_0001"
down_revision = None
branch_labels = None
depends_on = None


def _load_upgrade_statements() -> list[str]:
    sql_path = Path(__file__).resolve().parents[2] / "sql" / "001_init_schema.sql"
    sql_text = sql_path.read_text(encoding="utf-8")
    return [statement.strip() for statement in sql_text.split("-- statement-break") if statement.strip()]


def upgrade() -> None:
    bind = op.get_bind()
    for statement in _load_upgrade_statements():
        bind.exec_driver_sql(statement)


def downgrade() -> None:
    bind = op.get_bind()
    tables = [
        "ops_audit_log",
        "ops_notification_record",
        "ops_integration_event_log",
        "ops_integration_config",
        "report_distribution",
        "report_record",
        "bug_sync_record",
        "bug_comment",
        "bug_ticket",
        "exec_artifact",
        "exec_case_result",
        "exec_job",
        "exec_plan_case_rel",
        "exec_plan",
        "qa_test_case_param",
        "qa_test_case_step",
        "qa_test_case_version",
        "qa_test_case",
        "qa_test_point_version",
        "qa_test_point",
        "review_issue",
        "review_comment",
        "review_participant",
        "review_task",
        "req_requirement_tag_rel",
        "req_tag",
        "req_requirement_version",
        "req_requirement",
        "ops_file_asset",
        "ops_ai_generation_run",
        "sys_environment",
        "sys_module",
        "sys_project_member",
        "sys_release",
        "sys_role_permission",
        "sys_user_role",
        "sys_project",
        "sys_permission",
        "sys_role",
        "sys_user",
    ]
    for table in tables:
        bind.exec_driver_sql(f"DROP TABLE IF EXISTS {table} CASCADE")
