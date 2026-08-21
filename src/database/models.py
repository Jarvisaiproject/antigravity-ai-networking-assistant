import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from src.database.session import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    goals = relationship("NetworkingGoal", back_populates="user")
    saved_candidates = relationship("SavedCandidate", back_populates="user")
    posts = relationship("LinkedInPost", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

class UserPreference(Base):
    __tablename__ = "user_preferences"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    current_role = Column(String(255), nullable=False)
    experience_level = Column(String(100), nullable=False)
    skills = Column(JSON, default=list)
    industry = Column(String(255), nullable=False)
    country = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    user_linkedin_url = Column(String(255), nullable=True)
    career_interests = Column(Text, nullable=True)
    preferred_communication_style = Column(String(100), default="Professional")
    target_roles = Column(JSON, default=list)
    target_companies = Column(JSON, default=list)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="preferences")

class NetworkingGoal(Base):
    __tablename__ = "networking_goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    goal_name = Column(String(255), nullable=False)

    user = relationship("User", back_populates="goals")

class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    country = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    linkedin_url = Column(String(255), nullable=True)
    skills = Column(JSON, default=list)
    experience = Column(String(100), nullable=False)
    seniority = Column(String(100), default="Mid-Senior")
    field = Column(String(100), nullable=False)
    industry = Column(String(100), nullable=False)
    source = Column(String(100), default="Manual Entry")
    raw_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    scores = relationship("CandidateScore", back_populates="candidate", uselist=False)
    saved_records = relationship("SavedCandidate", back_populates="candidate")
    message_drafts = relationship("MessageDraft", back_populates="candidate")
    conversations = relationship("Conversation", back_populates="candidate")
    followups = relationship("FollowUp", back_populates="candidate")

class CandidateSource(Base):
    __tablename__ = "candidate_sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=False)
    status = Column(String(50), default="ACTIVE")
    records_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class CandidateScore(Base):
    __tablename__ = "candidate_scores"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=False)
    total_score = Column(Float, nullable=False)
    field_match = Column(Float, default=0.0)
    role_match = Column(Float, default=0.0)
    skills_match = Column(Float, default=0.0)
    industry_match = Column(Float, default=0.0)
    experience_match = Column(Float, default=0.0)
    company_match = Column(Float, default=0.0)
    location_match = Column(Float, default=0.0)
    explanation = Column(Text, nullable=False)
    breakdown_json = Column(JSON, nullable=True)
    calculated_at = Column(DateTime, default=datetime.datetime.utcnow)

    candidate = relationship("CandidateProfile", back_populates="scores")

class SavedCandidate(Base):
    __tablename__ = "saved_candidates"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=False)
    status = Column(String(100), default="DISCOVERED")
    note = Column(Text, nullable=True)
    saved_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="saved_candidates")
    candidate = relationship("CandidateProfile", back_populates="saved_records")

class MessageDraft(Base):
    __tablename__ = "message_drafts"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=False)
    text = Column(Text, nullable=False)
    tone = Column(String(50), default="Professional")
    status = Column(String(50), default="DRAFT")
    generated_at = Column(DateTime, default=datetime.datetime.utcnow)

    candidate = relationship("CandidateProfile", back_populates="message_drafts")

class LinkedInPost(Base):
    __tablename__ = "linkedin_posts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    post_type = Column(String(100), default="Tech Insight") # Tech Insight, Project Showcase, AI Development, Milestone
    tone = Column(String(50), default="Insightful")
    hashtags = Column(JSON, default=list)
    status = Column(String(50), default="DRAFT") # DRAFT, PUBLISHED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="posts")

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=False)
    status = Column(String(50), default="Waiting")
    last_interaction = Column(DateTime, default=datetime.datetime.utcnow)

    candidate = relationship("CandidateProfile", back_populates="conversations")
    messages = relationship("ConversationMessage", back_populates="conversation")

class ConversationMessage(Base):
    __tablename__ = "conversation_messages"
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    sender = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")

class FollowUp(Base):
    __tablename__ = "followups"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=False)
    last_contact_date = Column(DateTime, default=datetime.datetime.utcnow)
    followup_date = Column(DateTime, nullable=False)
    reason = Column(String(255), nullable=False)
    suggested_message = Column(Text, nullable=True)
    status = Column(String(50), default="Waiting for response")

    candidate = relationship("CandidateProfile", back_populates="followups")

class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("automation_sessions.id"), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    icon = Column(String(10), default="ℹ️")
    action_type = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    metadata_json = Column(JSON, nullable=True)

class AutomationSession(Base):
    __tablename__ = "automation_sessions"
    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(50), default="IDLE")
    criteria_json = Column(JSON, nullable=False)
    settings_json = Column(JSON, nullable=False)
    candidates_processed = Column(Integer, default=0)
    high_matches = Column(Integer, default=0)
    candidates_saved = Column(Integer, default=0)
    messages_generated = Column(Integer, default=0)
    total_tasks = Column(Integer, default=0)
    completed_tasks = Column(Integer, default=0)
    failed_tasks = Column(Integer, default=0)
    tokens_used = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    current_task_description = Column(String(255), default="Initializing session")
    current_progress_percent = Column(Float, default=0.0)
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    tasks = relationship("AutomationTask", back_populates="session")

class AutomationTask(Base):
    __tablename__ = "automation_tasks"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("automation_sessions.id"), nullable=False)
    task_type = Column(String(100), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), nullable=True)
    status = Column(String(50), default="PENDING")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    result_json = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)

    session = relationship("AutomationSession", back_populates="tasks")

class Integration(Base):
    __tablename__ = "integrations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    provider = Column(String(100), nullable=False)
    is_connected = Column(Boolean, default=False)
    access_token = Column(Text, nullable=True)
    extra_data_json = Column(JSON, default=dict)
    capabilities_json = Column(JSON, default=list)
    last_sync = Column(DateTime, nullable=True)

    permissions = relationship("IntegrationPermission", back_populates="integration")

class IntegrationPermission(Base):
    __tablename__ = "integration_permissions"
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    permission_name = Column(String(100), nullable=False)
    granted = Column(Boolean, default=False)

    integration = relationship("Integration", back_populates="permissions")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    details = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")
