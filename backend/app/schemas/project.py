from pydantic import BaseModel


class ProjectCreateRequest(BaseModel):
    project_code: str
    project_name: str
    owner_id: int
    status: str = "PLANNING"
    description: str | None = None


class ProjectUpdateRequest(BaseModel):
    project_name: str | None = None
    owner_id: int | None = None
    status: str | None = None
    description: str | None = None


class ProjectSummary(BaseModel):
    project_id: int
    project_code: str
    project_name: str
    status: str
    owner_id: int
    description: str | None = None


class ProjectDetail(ProjectSummary):
    requirement_count: int = 0
    review_task_count: int = 0
    test_point_count: int = 0
