from typing import Any

from pydantic import BaseModel, Field


class ResponseEnvelope(BaseModel):
    success: bool = True
    message: str = "ok"
    data: Any | None = None

    @classmethod
    def ok(cls, data: Any = None, message: str = "ok") -> "ResponseEnvelope":
        return cls(success=True, message=message, data=data)


class PaginationQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=200)


class PaginatedPayload(BaseModel):
    items: list[Any]
    total: int
    page: int
    page_size: int
