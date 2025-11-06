from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class ReportBase(BaseModel):
    project_id: int
    report_date: date
    title: Optional[str] = None


class ReportCreate(ReportBase):
    pass


class ReportResponse(ReportBase):
    id: int
    report_type: str
    docx_path: Optional[str] = None
    pdf_path: Optional[str] = None
    observation_count: int = 0
    task_count: int = 0
    issue_count: int = 0
    safety_concern_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
