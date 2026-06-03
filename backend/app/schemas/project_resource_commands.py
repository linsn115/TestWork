from pydantic import BaseModel


class ReleaseCreateRequest(BaseModel):
    release_code: str
    release_name: str
    status: str = "PLANNING"
    description: str | None = None


class ReleaseUpdateRequest(BaseModel):
    release_name: str | None = None
    status: str | None = None
    description: str | None = None


class ModuleCreateRequest(BaseModel):
    module_code: str
    module_name: str
    parent_id: int | None = None
    path: str | None = None
    sort_no: int = 0
    status: str = "ACTIVE"


class ModuleUpdateRequest(BaseModel):
    module_name: str | None = None
    parent_id: int | None = None
    path: str | None = None
    sort_no: int | None = None
    status: str | None = None


class EnvironmentCreateRequest(BaseModel):
    env_code: str
    env_name: str
    env_type: str
    base_url: str | None = None
    status: str = "ACTIVE"


class EnvironmentUpdateRequest(BaseModel):
    env_name: str | None = None
    env_type: str | None = None
    base_url: str | None = None
    status: str | None = None
