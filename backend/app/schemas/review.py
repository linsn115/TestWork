from pydantic import BaseModel, Field


class ReviewTaskCreateRequest(BaseModel):
    project_id: int
    requirement_id: int
    requirement_version_id: int
    title: str
    deadline_at: str | None = None
    owner_id: int | None = None
    participant_user_ids: list[int] = Field(default_factory=list)


class ReviewCommentCreateRequest(BaseModel):
    requirement_version_id: int
    anchor_type: str
    anchor_ref: str | None = None
    content: str
    comment_type: str = "NORMAL"


class ReviewIssueCreateRequest(BaseModel):
    issue_type: str
    severity: str | None = None
    title: str
    description: str | None = None
    owner_id: int | None = None


class ReviewIssueUpdateRequest(BaseModel):
    status: str
    resolution: str | None = None


class ReviewConclusionRequest(BaseModel):
    conclusion: str
    summary: str | None = None
