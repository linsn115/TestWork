from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.models.base import Base
from app.db.models.bug import BugTicket
from app.db.models.execution import ExecutionJob, ExecutionPlan, ExecutionPlanCaseRel
from app.db.models.project import Project
from app.db.models.report import ReportRecord
from app.db.models.requirement import Requirement, RequirementVersion
from app.db.models.review import ReviewComment, ReviewIssue, ReviewParticipant, ReviewTask
from app.db.models.test_case import TestCase as DbTestCase, TestCaseVersion as DbTestCaseVersion
from app.db.models.test_point import TestPoint as DbTestPoint, TestPointVersion as DbTestPointVersion
from app.db.models.user import User
from app.main import app


SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    future=True,
)
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
    future=True,
)

RESET_TABLES = [
    ReportRecord.__table__,
    BugTicket.__table__,
    ExecutionJob.__table__,
    ExecutionPlanCaseRel.__table__,
    ExecutionPlan.__table__,
    DbTestCaseVersion.__table__,
    DbTestCase.__table__,
    DbTestPointVersion.__table__,
    DbTestPoint.__table__,
    ReviewComment.__table__,
    ReviewIssue.__table__,
    ReviewParticipant.__table__,
    ReviewTask.__table__,
    RequirementVersion.__table__,
    Requirement.__table__,
    Project.__table__,
    User.__table__,
]


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
Base.metadata.create_all(bind=engine)


@pytest.fixture(autouse=True)
def reset_db() -> None:
    with engine.begin() as connection:
        for table in RESET_TABLES:
            connection.execute(table.delete())
    yield
    with engine.begin() as connection:
        for table in RESET_TABLES:
            connection.execute(table.delete())


def test_health_check() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["status"] == "ok"


def test_openapi_exposes_frontend_contract_paths() -> None:
    response = client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]

    expected_paths = {
        "/api/v1/health",
        "/api/v1/users",
        "/api/v1/projects",
        "/api/v1/projects/{project_id}",
        "/api/v1/projects/{project_id}/releases",
        "/api/v1/projects/{project_id}/environments",
        "/api/v1/projects/{project_id}/modules",
        "/api/v1/requirements",
        "/api/v1/requirements/{requirement_id}",
        "/api/v1/requirements/{requirement_id}/drilldown",
        "/api/v1/requirements/{requirement_id}/versions",
        "/api/v1/review-tasks",
        "/api/v1/review-tasks/{review_task_id}/drilldown",
        "/api/v1/test-points",
        "/api/v1/test-points/generate",
        "/api/v1/test-points/{test_point_id}/versions",
        "/api/v1/test-cases",
        "/api/v1/test-cases/generate",
        "/api/v1/test-cases/{test_case_id}/versions",
        "/api/v1/executions/plans",
        "/api/v1/executions/plans/{execution_plan_id}",
        "/api/v1/executions/jobs",
        "/api/v1/executions/jobs/{execution_job_id}",
        "/api/v1/bugs",
        "/api/v1/bugs/{bug_id}",
        "/api/v1/reports",
        "/api/v1/reports/{report_id}",
    }

    assert expected_paths <= set(paths)


def test_frontend_list_envelopes_and_detail_fields() -> None:
    list_contracts = [
        (
            "/api/v1/users",
            {"user_id", "username", "display_name", "status"},
        ),
        (
            "/api/v1/projects",
            {"project_id", "project_code", "project_name", "status", "requirement_count"},
        ),
        (
            "/api/v1/requirements",
            {"requirement_id", "requirement_code", "title", "status", "current_version_no"},
        ),
        ("/api/v1/review-tasks", {"review_task_id", "requirement_id", "title", "status"}),
        ("/api/v1/test-points", {"test_point_id", "requirement_id", "title", "coverage_type", "status"}),
        ("/api/v1/test-cases", {"test_case_id", "requirement_id", "title", "framework_type", "status"}),
        ("/api/v1/executions/plans", {"execution_plan_id", "plan_name", "status", "trigger_type"}),
        ("/api/v1/executions/jobs", {"execution_job_id", "execution_plan_id", "status", "framework_type"}),
        ("/api/v1/bugs", {"bug_id", "bug_no", "title", "severity", "status"}),
        ("/api/v1/reports", {"report_id", "report_no", "report_type", "publish_status"}),
    ]

    for path, expected_item_keys in list_contracts:
        response = client.get(path)
        assert_success_envelope(response)
        payload = response.json()["data"]
        assert {"items", "total", "page", "page_size"} <= set(payload)
        assert payload["page"] == 1
        assert isinstance(payload["items"], list)
        assert payload["items"], f"{path} should include seeded data for frontend smoke checks"
        assert expected_item_keys <= set(payload["items"][0])

    detail_contracts = [
        (
            "/api/v1/projects/1/releases",
            None,
        ),
        (
            "/api/v1/projects/1/environments",
            None,
        ),
        (
            "/api/v1/projects/1/modules",
            None,
        ),
        (
            "/api/v1/requirements/1/drilldown",
            {"requirement_id", "current_version", "relations", "reviews", "test_points", "test_cases"},
        ),
        (
            "/api/v1/review-tasks/1/drilldown",
            {"review_task_id", "participant_user_ids", "comment_count", "issue_count", "comments", "issues"},
        ),
        ("/api/v1/test-points/1/versions", None),
        ("/api/v1/test-cases/1/versions", None),
        (
            "/api/v1/executions/plans/1",
            {"execution_plan_id", "plan_no", "scope_type", "framework_types", "linked_case_version_ids"},
        ),
        (
            "/api/v1/executions/jobs/1",
            {"execution_job_id", "job_no", "execution_plan_id", "retry_count"},
        ),
        ("/api/v1/bugs/1", {"bug_id", "bug_no", "requirement_id", "sync_status"}),
        ("/api/v1/reports/1", {"report_id", "report_no", "version_no", "risk_summary"}),
    ]

    for path, expected_keys in detail_contracts:
        response = client.get(path)
        assert_success_envelope(response)
        payload = response.json()["data"]
        if expected_keys is None:
            assert isinstance(payload, list)
            assert payload
        else:
            assert expected_keys <= set(payload)


def assert_success_envelope(response) -> None:
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert "message" in body
    assert "data" in body


def test_project_update_and_duplicate_code() -> None:
    create_response = client.post(
        "/api/v1/projects",
        json={
            "project_code": "atp-web",
            "project_name": "Web Regression",
            "owner_id": 1,
        },
    )
    assert create_response.status_code == 200
    project_id = create_response.json()["data"]["project_id"]

    duplicate_response = client.post(
        "/api/v1/projects",
        json={
            "project_code": "ATP-WEB",
            "project_name": "Duplicate",
            "owner_id": 1,
        },
    )
    assert duplicate_response.status_code == 409

    update_response = client.put(
        f"/api/v1/projects/{project_id}",
        json={"status": "IN_PROGRESS", "description": "Owns web regression scope."},
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["status"] == "IN_PROGRESS"
    assert update_response.json()["data"]["description"] == "Owns web regression scope."


def test_user_create_and_project_assign_owner() -> None:
    users_response = client.get("/api/v1/users")
    assert users_response.status_code == 200
    seeded_usernames = [item["username"] for item in users_response.json()["data"]["items"]]
    assert "owner" in seeded_usernames
    assert "reviewer" in seeded_usernames

    create_user_response = client.post(
        "/api/v1/users",
        json={
            "username": "zhangsan",
            "display_name": "张三",
            "email": "zhangsan@example.com",
        },
    )
    assert create_user_response.status_code == 200
    user_id = create_user_response.json()["data"]["user_id"]

    create_project_response = client.post(
        "/api/v1/projects",
        json={
            "project_code": "ATP-USER-OWNER",
            "project_name": "User Owner Project",
            "owner_id": user_id,
        },
    )
    assert create_project_response.status_code == 200
    assert create_project_response.json()["data"]["owner_id"] == user_id

    project_id = create_project_response.json()["data"]["project_id"]

    create_release_response = client.post(
        f"/api/v1/projects/{project_id}/releases",
        json={
            "release_code": "2.0.0",
            "release_name": "Release 2.0",
        },
    )
    assert create_release_response.status_code == 200

    create_module_response = client.post(
        f"/api/v1/projects/{project_id}/modules",
        json={
            "module_code": "WEB",
            "module_name": "Web Module",
        },
    )
    assert create_module_response.status_code == 200

    create_environment_response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "env_code": "UAT",
            "env_name": "UAT Environment",
            "env_type": "TEST",
        },
    )
    assert create_environment_response.status_code == 200

    release_id = create_release_response.json()["data"]["release_id"]
    module_id = create_module_response.json()["data"]["module_id"]
    environment_id = create_environment_response.json()["data"]["environment_id"]

    delete_release_response = client.delete(f"/api/v1/projects/{project_id}/releases/{release_id}")
    assert delete_release_response.status_code == 200

    delete_module_response = client.delete(f"/api/v1/projects/{project_id}/modules/{module_id}")
    assert delete_module_response.status_code == 200

    delete_environment_response = client.delete(
        f"/api/v1/projects/{project_id}/environments/{environment_id}"
    )
    assert delete_environment_response.status_code == 200


def test_user_create_rejects_duplicate_username() -> None:
    first_response = client.post(
        "/api/v1/users",
        json={
            "username": "lisi",
            "display_name": "李四",
            "email": "lisi@example.com",
        },
    )
    assert first_response.status_code == 200

    duplicate_response = client.post(
        "/api/v1/users",
        json={
            "username": "lisi",
            "display_name": "李四-重复",
            "email": "lisi-duplicate@example.com",
        },
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["message"] == "username already exists"


def test_project_create_rejects_unknown_owner() -> None:
    response = client.post(
        "/api/v1/projects",
        json={
            "project_code": "ATP-INVALID-OWNER",
            "project_name": "Invalid Owner Project",
            "owner_id": 999,
        },
    )
    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "owner not found"


def test_requirement_create_rejects_unknown_owner() -> None:
    response = client.post(
        "/api/v1/requirements",
        json={
            "project_id": 1,
            "release_id": 3001,
            "module_id": 4001,
            "requirement_code": "REQ-ATP-INVALID-OWNER",
            "title": "Invalid owner requirement",
            "content": "content",
            "acceptance_criteria": "criteria",
            "priority": "P1",
            "owner_id": 999,
        },
    )
    assert response.status_code == 404
    assert response.json()["message"] == "owner not found"


def test_review_create_rejects_unknown_participant() -> None:
    response = client.post(
        "/api/v1/review-tasks",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "requirement_version_id": 1,
            "title": "Review with invalid participant",
            "participant_user_ids": [999],
        },
    )
    assert response.status_code == 404
    assert response.json()["message"] == "participant not found"


def test_requirement_versioning_and_baseline() -> None:
    create_response = client.post(
        "/api/v1/requirements",
        json={
            "project_id": 1,
            "release_id": 3001,
            "module_id": 4001,
            "requirement_code": "REQ-ATP-NEW",
            "title": "Add execution dashboard",
            "content": "Provide a dashboard for execution progress and trend reporting.",
            "acceptance_criteria": "Users can view status, trend, and risk summaries.",
            "priority": "P1",
            "owner_id": 1,
        },
    )
    assert create_response.status_code == 200
    requirement_id = create_response.json()["data"]["requirement_id"]

    update_response = client.put(
        f"/api/v1/requirements/{requirement_id}",
        json={
            "title": "Add execution dashboard v2",
            "content": "Extend the dashboard with failure diagnostics and retry summaries.",
            "acceptance_criteria": "Users can filter, inspect failure logs, and compare retries.",
            "priority": "P0",
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["current_version_no"] == 2

    versions_response = client.get(f"/api/v1/requirements/{requirement_id}/versions")
    assert versions_response.status_code == 200
    latest_version_id = versions_response.json()["data"][0]["requirement_version_id"]

    version_detail_response = client.get(
        f"/api/v1/requirements/{requirement_id}/versions/{latest_version_id}"
    )
    assert version_detail_response.status_code == 200
    assert version_detail_response.json()["data"]["title"] == "Add execution dashboard v2"

    baseline_response = client.post(
        f"/api/v1/requirements/{requirement_id}/baseline",
        json={"requirement_version_id": latest_version_id},
    )
    assert baseline_response.status_code == 200
    assert baseline_response.json()["data"]["is_baseline"] is True

    detail_response = client.get(f"/api/v1/requirements/{requirement_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["title"] == "Add execution dashboard v2"
    assert detail_response.json()["data"]["current_version"]["review_status"] == "PENDING_REVIEW"

    drilldown_response = client.get(f"/api/v1/requirements/{requirement_id}/drilldown")
    assert drilldown_response.status_code == 200
    assert drilldown_response.json()["data"]["reviews"] == []
    assert drilldown_response.json()["data"]["test_points"] == []
    assert drilldown_response.json()["data"]["test_cases"] == []

    project_response = client.get("/api/v1/projects/1")
    assert project_response.status_code == 200
    assert project_response.json()["data"]["requirement_count"] == 2


def test_review_workflow_updates_requirement_state() -> None:
    create_response = client.post(
        "/api/v1/review-tasks",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "requirement_version_id": 1,
            "title": "Requirement review for seed requirement",
            "participant_user_ids": [1, 2],
        },
    )
    assert create_response.status_code == 200
    review_task_id = create_response.json()["data"]["review_task_id"]

    comment_response = client.post(
        f"/api/v1/review-tasks/{review_task_id}/comments",
        json={
            "requirement_version_id": 1,
            "anchor_type": "SECTION",
            "anchor_ref": "1.2",
            "content": "Need a clearer rollback rule.",
        },
    )
    assert comment_response.status_code == 200

    issue_response = client.post(
        f"/api/v1/review-tasks/{review_task_id}/issues",
        json={
            "issue_type": "BLOCKING",
            "severity": "HIGH",
            "title": "Rollback requirement missing",
            "description": "The version lacks a rollback workflow.",
        },
    )
    assert issue_response.status_code == 200
    review_issue_id = issue_response.json()["data"]["review_issue_id"]

    blocked_response = client.post(
        f"/api/v1/review-tasks/{review_task_id}/conclusion",
        json={"conclusion": "PASS", "summary": "Should fail while a blocking issue is open."},
    )
    assert blocked_response.status_code == 409

    close_issue_response = client.patch(
        f"/api/v1/review-tasks/{review_task_id}/issues/{review_issue_id}",
        json={"status": "CLOSED", "resolution": "Rollback flow added to the requirement."},
    )
    assert close_issue_response.status_code == 200
    assert close_issue_response.json()["data"]["status"] == "CLOSED"

    comments_response = client.get(f"/api/v1/review-tasks/{review_task_id}/comments")
    assert comments_response.status_code == 200
    assert len(comments_response.json()["data"]) == 1

    drilldown_response = client.get(f"/api/v1/review-tasks/{review_task_id}/drilldown")
    assert drilldown_response.status_code == 200
    assert len(drilldown_response.json()["data"]["comments"]) == 1
    assert len(drilldown_response.json()["data"]["issues"]) == 1

    conclusion_response = client.post(
        f"/api/v1/review-tasks/{review_task_id}/conclusion",
        json={"conclusion": "PASS", "summary": "Ready for implementation."},
    )
    assert conclusion_response.status_code == 200
    assert conclusion_response.json()["data"]["status"] == "COMPLETED"

    requirement_response = client.get("/api/v1/requirements/1")
    assert requirement_response.status_code == 200
    assert requirement_response.json()["data"]["status"] == "CONFIRMED"
    assert requirement_response.json()["data"]["current_version"]["review_status"] == "APPROVED"


def test_generate_and_confirm_test_points() -> None:
    generate_response = client.post(
        "/api/v1/test-points/generate",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "requirement_version_id": 1,
            "template_version": "tp-v1",
        },
    )
    assert generate_response.status_code == 200
    generated_items = generate_response.json()["data"]["items"]
    version_ids = [item["test_point_version_id"] for item in generated_items]
    test_point_id = generated_items[0]["test_point_id"]

    detail_response = client.get(f"/api/v1/test-points/{test_point_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["status"] == "PENDING_CONFIRM"

    versions_response = client.get(f"/api/v1/test-points/{test_point_id}/versions")
    assert versions_response.status_code == 200
    assert versions_response.json()["data"][0]["test_point_version_id"] == version_ids[0]

    confirm_response = client.post(
        "/api/v1/test-points/confirm",
        json={
            "test_point_version_ids": version_ids,
            "action": "CONFIRM",
            "reason": "Accept generated points.",
        },
    )
    assert confirm_response.status_code == 200
    assert all(item["status"] == "CONFIRMED" for item in confirm_response.json()["data"])

    list_response = client.get("/api/v1/test-points", params={"requirement_id": 1})
    assert list_response.status_code == 200
    assert list_response.json()["data"]["total"] == 3


def test_generate_test_case_and_list_versions() -> None:
    generate_points_response = client.post(
        "/api/v1/test-points/generate",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "requirement_version_id": 1,
            "template_version": "tp-v1",
        },
    )
    assert generate_points_response.status_code == 200
    point_version = generate_points_response.json()["data"]["items"][0]

    generate_case_response = client.post(
        "/api/v1/test-cases/generate",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "test_point_id": point_version["test_point_id"],
            "test_point_version_id": point_version["test_point_version_id"],
            "framework_type": "API",
        },
    )
    assert generate_case_response.status_code == 200
    test_case_version = generate_case_response.json()["data"]["items"][0]
    test_case_id = test_case_version["test_case_id"]

    detail_response = client.get(f"/api/v1/test-cases/{test_case_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["status"] == "PENDING_CONFIRM"

    versions_response = client.get(f"/api/v1/test-cases/{test_case_id}/versions")
    assert versions_response.status_code == 200
    assert versions_response.json()["data"][0]["test_case_version_id"] == test_case_version["test_case_version_id"]


def test_execution_plan_job_bug_and_report_flow() -> None:
    plans_response = client.get("/api/v1/executions/plans")
    assert plans_response.status_code == 200
    seeded_plan = plans_response.json()["data"]["items"][0]
    assert seeded_plan["status"] == "PUBLISHED"

    filtered_plans_response = client.get(
        "/api/v1/executions/plans", params={"project_id": 1, "status": "PUBLISHED"}
    )
    assert filtered_plans_response.status_code == 200
    assert filtered_plans_response.json()["data"]["total"] == 1

    test_cases_response = client.get("/api/v1/test-cases")
    assert test_cases_response.status_code == 200
    seeded_test_case_id = test_cases_response.json()["data"]["items"][0]["test_case_id"]
    test_case_versions_response = client.get(f"/api/v1/test-cases/{seeded_test_case_id}/versions")
    assert test_case_versions_response.status_code == 200
    seeded_test_case_version_id = test_case_versions_response.json()["data"][0]["test_case_version_id"]

    create_plan_response = client.post(
        "/api/v1/executions/plans",
        json={
            "project_id": 1,
            "release_id": 3001,
            "plan_name": "Nightly regression",
            "scope_type": "REQUIREMENT",
            "scope_ref": "REQ-ATP-001",
            "environment_id": 4001,
            "trigger_type": "MANUAL",
            "framework_types": ["API"],
            "test_case_version_ids": [seeded_test_case_version_id],
        },
    )
    assert create_plan_response.status_code == 200
    execution_plan_id = create_plan_response.json()["data"]["execution_plan_id"]

    create_job_response = client.post(
        "/api/v1/executions/jobs",
        json={
            "project_id": 1,
            "execution_plan_id": execution_plan_id,
            "release_id": 3001,
            "trigger_source": "MANUAL",
            "framework_type": "API",
        },
    )
    assert create_job_response.status_code == 200
    assert create_job_response.json()["data"]["status"] == "PENDING"

    filtered_jobs_response = client.get(
        "/api/v1/executions/jobs",
        params={"project_id": 1, "execution_plan_id": execution_plan_id, "status": "PENDING"},
    )
    assert filtered_jobs_response.status_code == 200
    assert filtered_jobs_response.json()["data"]["total"] == 1

    create_bug_response = client.post(
        "/api/v1/bugs/auto-create",
        json={
            "project_id": 1,
            "requirement_id": 1,
            "test_case_id": seeded_test_case_id,
            "title": "API regression failed on import flow",
            "description": "Regression test failed when validating version markers.",
            "severity": "CRITICAL",
            "external_system": "JIRA",
        },
    )
    assert create_bug_response.status_code == 200
    assert create_bug_response.json()["data"]["status"] == "NEW"

    bugs_response = client.get("/api/v1/bugs")
    assert bugs_response.status_code == 200
    assert bugs_response.json()["data"]["total"] == 2

    filtered_bugs_response = client.get(
        "/api/v1/bugs", params={"project_id": 1, "requirement_id": 1, "status": "NEW"}
    )
    assert filtered_bugs_response.status_code == 200
    assert filtered_bugs_response.json()["data"]["total"] == 2

    create_report_response = client.post(
        "/api/v1/reports/generate",
        json={
            "project_id": 1,
            "release_id": 3001,
            "report_type": "RELEASE",
            "scope_ref": "1.0.0",
            "conclusion_level": "MEDIUM_RISK",
        },
    )
    assert create_report_response.status_code == 200
    assert create_report_response.json()["data"]["publish_status"] == "PENDING_CONFIRM"

    reports_response = client.get("/api/v1/reports")
    assert reports_response.status_code == 200
    assert reports_response.json()["data"]["total"] == 2

    filtered_reports_response = client.get(
        "/api/v1/reports",
        params={"project_id": 1, "release_id": 3001, "publish_status": "PENDING_CONFIRM"},
    )
    assert filtered_reports_response.status_code == 200
    assert filtered_reports_response.json()["data"]["total"] == 1
