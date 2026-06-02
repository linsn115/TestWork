from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenPayload(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int


class UserProfile(BaseModel):
    user_id: int
    username: str
    display_name: str
    email: EmailStr
    roles: list[str]
    project_ids: list[int]
