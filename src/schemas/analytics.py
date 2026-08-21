from pydantic import BaseModel
from typing import List, Dict, Any

class PipelineMetrics(BaseModel):
    discovered: int
    reviewing: int
    saved: int
    approved: int
    contacted: int
    connected: int
    conversation: int
    followup: int
    completed: int
    skipped: int

class AnalyticsSummaryResponse(BaseModel):
    candidates_discovered: int
    candidates_saved: int
    candidates_skipped: int
    messages_generated: int
    messages_approved: int
    messages_marked_sent: int
    connections: int
    replies: int
    active_conversations: int
    pending_followups: int
    average_match_score: float
    reply_rate_percent: float
    connection_rate_percent: float
    pipeline: PipelineMetrics
    activity_timeline: List[Dict[str, Any]] = []
