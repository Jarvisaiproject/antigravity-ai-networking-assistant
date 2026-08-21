from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ConversationMessageCreate(BaseModel):
    sender: str # user or candidate
    content: str

class ConversationMessageResponse(ConversationMessageCreate):
    id: int
    conversation_id: int
    sent_at: datetime

    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    id: int
    candidate_id: int
    candidate_name: Optional[str] = None
    candidate_role: Optional[str] = None
    status: str
    last_interaction: datetime
    messages: List[ConversationMessageResponse] = []

    class Config:
        from_attributes = True

class ReplyAssistantRequest(BaseModel):
    conversation_id: int
    last_received_message: str
    tone: Optional[str] = "Professional"
