from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class CandidateScoreResponse(BaseModel):
    total_score: float
    field_match: float
    role_match: float
    skills_match: float
    industry_match: float
    experience_match: float
    company_match: float
    location_match: float
    explanation: str
    breakdown_json: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class CandidateCreate(BaseModel):
    name: str
    role: str
    company: str
    location: str
    country: str
    city: str
    linkedin_url: Optional[str] = None
    skills: List[str]
    experience: str
    seniority: Optional[str] = "Mid-Senior"
    field: str
    industry: str
    source: Optional[str] = "Manual Entry"

class CandidateResponse(CandidateCreate):
    id: int
    created_at: datetime
    scores: Optional[CandidateScoreResponse] = None
    saved_status: Optional[str] = None
    note: Optional[str] = None

    class Config:
        from_attributes = True

class CandidateFilterCriteria(BaseModel):
    field: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    role: Optional[str] = None
    experience: Optional[str] = None
    skills: Optional[List[str]] = None
    industry: Optional[str] = None
    company: Optional[str] = None
    seniority: Optional[str] = None
    networking_goal: Optional[str] = None
    min_match_score: Optional[float] = 0.0

class CandidateStatusUpdate(BaseModel):
    status: str
    note: Optional[str] = None
