from pydantic import BaseModel


class ReportSummary(BaseModel):
    report_id: int
    report_no: str
    report_type: str
    publish_status: str
    conclusion_level: str | None = None


class ReportDetail(ReportSummary):
    project_id: int
    release_id: int | None = None
    scope_ref: str | None = None
    version_no: int
    risk_summary: str | None = None
    ai_summary: str | None = None


class ReportGenerateRequest(BaseModel):
    project_id: int
    release_id: int | None = None
    report_type: str
    scope_ref: str | None = None
    conclusion_level: str | None = None
