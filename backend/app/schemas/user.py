from pydantic import BaseModel


class UserCreateRequest(BaseModel):
    username: str
    display_name: str
    email: str | None = None


class UserSummary(BaseModel):
    user_id: int
    username: str
    display_name: str
    email: str | None = None
    status: str
