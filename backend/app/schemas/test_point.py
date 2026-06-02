from pydantic import BaseModel


class TestPointGenerateRequest(BaseModel):
    project_id: int
    requirement_id: int
    requirement_version_id: int
    template_version: str | None = None


class TestPointConfirmRequest(BaseModel):
    test_point_version_ids: list[int]
    action: str
    reason: str | None = None


class TestPointSummary(BaseModel):
    test_point_id: int
    requirement_id: int
    title: str
    coverage_type: str
    status: str
