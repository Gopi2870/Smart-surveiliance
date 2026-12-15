from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CameraBase(BaseModel):
    camera_name: Optional[str] = "Unnamed Camera"
    camera_location: Optional[str] = "Unknown Location"
    camera_type: Optional[str] = "RTSP"
    rtsp_url: Optional[str] = None
    status: Optional[str] = "Offline"

class CameraCreate(CameraBase):
    pass

class CameraUpdate(BaseModel):
    camera_name: Optional[str] = None
    camera_location: Optional[str] = None
    camera_type: Optional[str] = None
    rtsp_url: Optional[str] = None
    status: Optional[str] = None

class CameraResponse(CameraBase):
    id: int
    last_active: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
