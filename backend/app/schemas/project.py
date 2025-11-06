from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    name: str
    location: Optional[str] = None
    description: Optional[str] = None
    manager_name: Optional[str] = None
    manager_email: Optional[str] = None
    status: str = "active"


class ProjectCreate(ProjectBase):
    organization_id: int


class ProjectResponse(ProjectBase):
    id: int
    organization_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
