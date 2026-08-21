from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class UserPreferenceCreate(BaseModel):
    name: str
    current_role: str
    experience_level: str
    skills: List[str]
    industry: str
    country: str
    city: str
    user_linkedin_url: Optional[str] = None
    career_interests: Optional[str] = None
    preferred_communication_style: Optional[str] = "Professional"
    target_roles: List[str] = []
    target_companies: List[str] = []
    goals: List[str] = []

class UserPreferenceResponse(UserPreferenceCreate):
    id: int
    user_id: int
    updated_at: datetime

    class Config:
        from_attributes = True

class UserProfileSwitchRequest(BaseModel):
    profile_id: int

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    preferences: Optional[UserPreferenceResponse] = None

    class Config:
        from_attributes = True
