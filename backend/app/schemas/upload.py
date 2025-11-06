from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    status: str
    message: str
    remote_path: str
    s3_url: str
    device: str
    project: str
