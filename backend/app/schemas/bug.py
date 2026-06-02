from pydantic import BaseModel


class BugSummary(BaseModel):
    bug_id: int
    bug_no: str
    title: str
    severity: str
    status: str
    external_system: str | None = None


class BugDetail(BugSummary):
    project_id: int
    requirement_id: int
    test_case_id: int | None = None
    description: str | None = None
    priority: str | None = None
    sync_status: str


class BugAutoCreateRequest(BaseModel):
    project_id: int
    requirement_id: int
    test_case_id: int | None = None
    title: str
    description: str | None = None
    severity: str
    external_system: str | None = None
