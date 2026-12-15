from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class RoleBase(BaseModel):
    name: str

class Role(RoleBase):
    id: int
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role_name: Optional[str] = "User"

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class User(BaseModel):
    id: int
    role_id: int
    full_name: str
    email: str
    is_active: bool
    created_at: datetime
    role: Optional[Role] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class DetectionBase(BaseModel):
    detection_type: str
    confidence: float
    severity: str
    bbox_x: Optional[float] = None
    bbox_y: Optional[float] = None
    bbox_w: Optional[float] = None
    bbox_h: Optional[float] = None
    frame_number: Optional[int] = None
    timestamp: Optional[datetime] = None
    user_id: Optional[int] = None
    camera_id: Optional[int] = None
    report_id: Optional[int] = None

class DetectionCreate(DetectionBase):
    pass

class Detection(DetectionBase):
    id: int
    incident_id: int
    class Config:
        from_attributes = True

class ReportBase(BaseModel):
    file_path: str

class Report(ReportBase):
    id: int
    incident_id: int
    generated_at: datetime
    class Config:
        from_attributes = True

class IncidentBase(BaseModel):
    file_name: Optional[str] = None
    location: Optional[str] = None

class IncidentCreate(IncidentBase):
    file_path: Optional[str] = None
    camera_id: Optional[int] = None

class Incident(IncidentBase):
    id: int
    user_id: Optional[int] = None
    camera_id: Optional[int] = None
    status: str
    created_at: datetime
    detections: List[Detection] = []
    report: Optional[Report] = None
    
    class Config:
        from_attributes = True

class ActivityLogBase(BaseModel):
    action: str
    target_type: Optional[str] = None
    target_id: Optional[int] = None

class ActivityLog(ActivityLogBase):
    id: int
    user_id: int
    timestamp: datetime
    class Config:
        from_attributes = True

class NotificationBase(BaseModel):
    title: str
    message: str
    alert_type: Optional[str] = None
    severity: Optional[str] = None

class Notification(NotificationBase):
    id: int
    user_id: Optional[int] = None
    camera_id: Optional[int] = None
    incident_id: Optional[int] = None
    is_read: bool
    timestamp: datetime
    class Config:
        from_attributes = True
