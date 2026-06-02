from pydantic import BaseModel


class RequirementSummary(BaseModel):
    requirement_id: int
    requirement_code: str
    title: str
    status: str
    current_version_no: int
    release_id: int | None = None


class RequirementVersionSummary(BaseModel):
    requirement_version_id: int
    requirement_id: int
    version_no: int
    review_status: str
    is_baseline: bool


class ReviewTaskSummary(BaseModel):
    review_task_id: int
    requirement_id: int
    title: str
    status: str
    conclusion: str | None = None
