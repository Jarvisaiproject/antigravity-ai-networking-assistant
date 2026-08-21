from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class PostGenerateRequest(BaseModel):
    topic: str
    post_type: Optional[str] = "Tech Insight" # Tech Insight, Project Showcase, AI Development, Milestone
    tone: Optional[str] = "Insightful" # Insightful, Storytelling, Technical, Punchy

class PostResponse(BaseModel):
    id: int
    user_id: int
    topic: str
    content: str
    post_type: str
    tone: str
    hashtags: List[str] = []
    status: str
    created_at: datetime
    composer_url: Optional[str] = "https://www.linkedin.com/feed/?shareActive=true"

    class Config:
        from_attributes = True
