from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FollowUpCreate(BaseModel):
    candidate_id: int
    followup_date: datetime
    reason: str
    suggested_message: Optional[str] = None

class FollowUpResponse(BaseModel):
    id: int
    candidate_id: int
    candidate_name: Optional[str] = None
    candidate_role: Optional[str] = None
    last_contact_date: datetime
    followup_date: datetime
    reason: str
    suggested_message: Optional[str] = None
    status: str

    class Config:
        from_attributes = True
