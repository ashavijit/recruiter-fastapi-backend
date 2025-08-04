from pydantic import BaseModel, EmailStr, ConfigDict, field_serializer
from typing import List, Optional
from datetime import datetime


class ContactLogEntry(BaseModel):
    timestamp: datetime
    status: str  # email_sent, follow_up_sent, replied, etc.
    notes: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)
    
    @field_serializer('timestamp')
    def serialize_timestamp(self, value: datetime) -> str:
        return value.isoformat() if value else None


class RecruiterBase(BaseModel):
    name: str
    email: EmailStr
    position: str
    company: str
    notes: Optional[str] = None
    follow_up_interval: int = 7  # in days
    max_follow_ups: int = 3


class RecruiterCreate(RecruiterBase):
    pass


class RecruiterUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    position: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None
    follow_up_interval: Optional[int] = None
    max_follow_ups: Optional[int] = None


class Recruiter(RecruiterBase):
    id: str
    user_email: str
    last_follow_up: Optional[datetime] = None
    follow_ups_sent: int = 0
    contact_log: List[ContactLogEntry] = []
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    @field_serializer('last_follow_up')
    def serialize_last_follow_up(self, value: Optional[datetime]) -> Optional[str]:
        return value.isoformat() if value else None
    
    @field_serializer('created_at')
    def serialize_created_at(self, value: datetime) -> str:
        return value.isoformat() if value else None
    
    @field_serializer('updated_at')
    def serialize_updated_at(self, value: datetime) -> str:
        return value.isoformat() if value else None


class RecruiterFilter(BaseModel):
    follow_up_due: Optional[bool] = None
    max_follow_ups_reached: Optional[bool] = None
    company: Optional[str] = None 