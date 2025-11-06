from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ObservationBase(BaseModel):
    type: str
    category: Optional[str] = None
    location: Optional[str] = None
    description: str
    severity: Optional[str] = None
    status: str = "open"
    assigned_to: Optional[str] = None


class ObservationCreate(ObservationBase):
    project_id: int
    device_id: int


class ObservationResponse(ObservationBase):
    id: int
    project_id: int
    device_id: int
    timestamp: datetime
    confidence_score: Optional[float] = None
    requires_review: bool = False
    created_at: datetime

    class Config:
        from_attributes = True
