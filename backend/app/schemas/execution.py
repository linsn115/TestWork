from pydantic import BaseModel


class ExecutionPlanSummary(BaseModel):
    execution_plan_id: int
    plan_name: str
    status: str
    trigger_type: str
    environment_id: int


class ExecutionPlanDetail(ExecutionPlanSummary):
    project_id: int
    release_id: int | None = None
    plan_no: str
    scope_type: str
    scope_ref: str | None = None
    framework_types: list[str]
    linked_case_version_ids: list[int]


class ExecutionJobSummary(BaseModel):
    execution_job_id: int
    execution_plan_id: int
    status: str
    framework_type: str
    trigger_source: str


class ExecutionJobDetail(ExecutionJobSummary):
    project_id: int
    release_id: int | None = None
    job_no: str
    retry_count: int
    summary_json: str | None = None


class ExecutionPlanCreateRequest(BaseModel):
    project_id: int
    release_id: int | None = None
    plan_name: str
    scope_type: str
    scope_ref: str | None = None
    environment_id: int
    trigger_type: str
    framework_types: list[str] = ["API"]
    test_case_version_ids: list[int] = []


class ExecutionJobCreateRequest(BaseModel):
    project_id: int
    execution_plan_id: int
    release_id: int | None = None
    trigger_source: str
    framework_type: str
