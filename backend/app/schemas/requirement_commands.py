from pydantic import BaseModel


class RequirementCreateRequest(BaseModel):
    project_id: int
    release_id: int | None = None
    module_id: int | None = None
    requirement_code: str
    title: str
    content: str
    acceptance_criteria: str | None = None
    priority: str | None = None
    owner_id: int


class RequirementUpdateRequest(BaseModel):
    title: str
    content: str
    acceptance_criteria: str | None = None
    priority: str | None = None


class RequirementBaselineRequest(BaseModel):
    requirement_version_id: int
