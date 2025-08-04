from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime


class WebSocketMessage(BaseModel):
    type: str
    data: Dict[str, Any]
    timestamp: datetime = datetime.utcnow()
    
    model_config = ConfigDict(from_attributes=True)


class ContactLogStreamMessage(WebSocketMessage):
    type: str = "contact_log"
    data: Dict[str, Any]


class ContactLogEntry(BaseModel):
    recruiter_id: str
    recruiter_name: str
    timestamp: datetime
    status: str
    notes: Optional[str] = None
    user_email: str
    
    model_config = ConfigDict(from_attributes=True)


class WebSocketConnection(BaseModel):
    user_email: str
    connection_id: str
    connected_at: datetime = datetime.utcnow()
    
    model_config = ConfigDict(from_attributes=True) 