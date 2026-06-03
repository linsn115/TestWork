from pydantic import BaseModel


class ModuleSummary(BaseModel):
    module_id: int
    project_id: int
    module_code: str
    module_name: str
    parent_id: int | None = None
    status: str
