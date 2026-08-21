from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MessageGenerateRequest(BaseModel):
    candidate_id: int
    tone: Optional[str] = "Professional" # Natural, Shorter, Casual, Professional
    custom_instruction: Optional[str] = None

class MessageDraftResponse(BaseModel):
    id: int
    candidate_id: int
    text: str
    tone: str
    status: str
    generated_at: datetime

    class Config:
        from_attributes = True

class MessageApprovalRequest(BaseModel):
    draft_id: int
    approved: bool
    edited_text: Optional[str] = None
