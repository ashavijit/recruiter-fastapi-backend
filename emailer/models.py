from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class EmailRequest(BaseModel):
    recruiter_id: str
    subject: str
    body: str
    attachments: Optional[List[str]] = None
    html_body: Optional[str] = None
    use_template: Optional[bool] = False
    template_name: Optional[str] = None
    template_variables: Optional[Dict[str, Any]] = None


class FollowUpRequest(BaseModel):
    recruiter_id: str
    custom_message: Optional[str] = None
    use_template: Optional[bool] = True
    template_variables: Optional[Dict[str, Any]] = None


class JobApplicationRequest(BaseModel):
    recruiter_id: str
    position_title: str
    company_name: str
    applicant_name: str
    applicant_title: str
    applicant_email: str
    applicant_phone: str
    years_experience: int
    field: str
    education: str
    location: str
    availability: str
    key_skills: List[Dict[str, str]]
    key_achievements: List[str]
    motivation_statement: str
    portfolio_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    attachments: Optional[List[str]] = None


class NetworkingRequest(BaseModel):
    recruiter_id: str
    connection_type: str
    industry: str
    company_name: str
    current_situation: str
    field_of_interest: str
    sender_name: str
    sender_title: str
    sender_email: str
    sender_phone: str
    years_experience: int
    field: str
    current_focus: str
    interests: str
    discussion_topics: List[str]
    linkedin_url: Optional[str] = None
    calendar_link: Optional[str] = None


class CustomTemplateRequest(BaseModel):
    recruiter_id: str
    template_name: str
    subject: str
    template_variables: Dict[str, Any]
    attachments: Optional[List[str]] = None


class EmailResponse(BaseModel):
    success: bool
    message: str
    email_id: Optional[str] = None
    thread_id: Optional[str] = None
    sent_at: Optional[str] = None
    gmail_status: Optional[str] = None
    follow_up_number: Optional[int] = None


class TemplateInfo(BaseModel):
    name: str
    description: str
    required_variables: List[str]
    optional_variables: List[str] 