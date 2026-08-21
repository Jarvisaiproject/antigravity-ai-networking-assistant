from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class AutomationCriteria(BaseModel):
    field: Optional[str] = "AI / Machine Learning"
    country: Optional[str] = "Germany"
    city: Optional[str] = "Berlin"
    role: Optional[str] = "Software Engineer"
    experience: Optional[str] = "Any"
    skills: List[str] = ["Python", "AI", "FastAPI"]
    industry: Optional[str] = "Artificial Intelligence"
    target_companies: List[str] = []
    networking_goal: Optional[str] = "Find collaborators"
    min_match_score: float = 80.0
    max_candidates: int = 100

class AutomationSettings(BaseModel):
    analyze_candidates: bool = True
    calculate_match_scores: bool = True
    filter_candidates: bool = True
    save_relevant_candidates: bool = True
    generate_messages: bool = True
    organize_candidates: bool = True
    update_internal_statuses: bool = True
    detect_duplicates: bool = True
    generate_followup_recommendations: bool = True
    maintain_activity_logs: bool = True

class AutomationLimits(BaseModel):
    max_ai_requests: Optional[int] = 500
    max_candidates: Optional[int] = 100
    max_duration_minutes: Optional[int] = 60
    estimated_budget_usd: Optional[float] = 5.00

class AutomationStartRequest(BaseModel):
    criteria: AutomationCriteria
    settings: AutomationSettings
    limits: Optional[AutomationLimits] = None

class AutomationTaskResponse(BaseModel):
    id: int
    session_id: int
    task_type: str
    candidate_id: Optional[int] = None
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result_json: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True

class ActivityResponse(BaseModel):
    id: int
    timestamp: datetime
    icon: str
    action_type: str
    message: str
    metadata_json: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class AutomationSessionResponse(BaseModel):
    id: int
    status: str # IDLE, STARTING, RUNNING, PAUSED, CANCELLING, CANCELLED, COMPLETED, ERROR
    criteria_json: Dict[str, Any]
    settings_json: Dict[str, Any]
    candidates_processed: int
    high_matches: int
    candidates_saved: int
    messages_generated: int
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    tokens_used: int
    estimated_cost: float
    current_task_description: str
    current_progress_percent: float
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
