from pydantic import BaseModel
from typing import List, Optional


class EmailRequest(BaseModel):
    recruiter_id: str
    subject: str
    body: str
    attachments: Optional[List[str]] = None


class FollowUpRequest(BaseModel):
    recruiter_id: str
    custom_message: Optional[str] = None


class EmailResponse(BaseModel):
    success: bool
    message: str
    email_id: Optional[str] = None 