from pydantic import BaseModel


class ReleaseSummary(BaseModel):
    release_id: int
    project_id: int
    release_code: str
    release_name: str
    status: str


class EnvironmentSummary(BaseModel):
    environment_id: int
    project_id: int
    env_code: str
    env_name: str
    env_type: str
    status: str
