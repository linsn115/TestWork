from pydantic import BaseModel


class TestCaseSummary(BaseModel):
    test_case_id: int
    requirement_id: int
    title: str
    framework_type: str
    status: str


class TestCaseGenerateRequest(BaseModel):
    project_id: int
    requirement_id: int
    test_point_id: int
    test_point_version_id: int
    framework_type: str = "API"
