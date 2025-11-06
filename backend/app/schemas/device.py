from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DeviceBase(BaseModel):
    serial_number: str
    model: str = "BOBLOV M5"
    status: str = "active"


class DeviceCreate(DeviceBase):
    organization_id: int


class DeviceResponse(DeviceBase):
    id: int
    organization_id: int
    assigned_to_user_id: Optional[int] = None
    assigned_to_project_id: Optional[int] = None
    battery_level: Optional[float] = None
    storage_used_gb: Optional[float] = None
    last_sync_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
