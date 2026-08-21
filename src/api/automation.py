from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import AutomationSession, Activity, User, AutomationTask
from src.schemas.automation import (
    AutomationStartRequest, AutomationSessionResponse, ActivityResponse, AutomationTaskResponse
)
from src.services.automation.engine import AutomationEngine

router = APIRouter(prefix="/api/automation", tags=["Automation"])

@router.post("/start", response_model=AutomationSessionResponse)
def start_automation(payload: AutomationStartRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    user_pref = user.preferences if user else None

    criteria_dict = payload.criteria.model_dump() if hasattr(payload.criteria, 'model_dump') else payload.criteria.dict()
    settings_dict = payload.settings.model_dump() if hasattr(payload.settings, 'model_dump') else payload.settings.dict()
    limits_dict = (payload.limits.model_dump() if hasattr(payload.limits, 'model_dump') else payload.limits.dict()) if payload.limits else {}

    session = AutomationEngine.start_session(
        db=db,
        criteria=criteria_dict,
        settings=settings_dict,
        limits=limits_dict,
        user_pref=user_pref
    )
    return session

@router.post("/{session_id}/step")
def process_automation_step(session_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    user_pref = user.preferences if user else None

    res = AutomationEngine.process_next_step(db, session_id, user_pref)
    return res

@router.get("/active", response_model=AutomationSessionResponse)
def get_active_session(db: Session = Depends(get_db)):
    session = db.query(AutomationSession).filter(
        AutomationSession.status.in_(["RUNNING", "STARTING", "PAUSED", "CANCELLING"])
    ).order_by(AutomationSession.id.desc()).first()

    if not session:
        session = db.query(AutomationSession).order_by(AutomationSession.id.desc()).first()

    if not session:
        session = AutomationSession(
            status="IDLE",
            criteria_json={},
            settings_json={},
            current_task_description="System Ready"
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    return session

@router.post("/{session_id}/pause", response_model=AutomationSessionResponse)
def pause_automation(session_id: int, db: Session = Depends(get_db)):
    session = AutomationEngine.pause_session(db, session_id)
    return session

@router.post("/{session_id}/resume", response_model=AutomationSessionResponse)
def resume_automation(session_id: int, db: Session = Depends(get_db)):
    session = AutomationEngine.resume_session(db, session_id)
    return session

@router.post("/{session_id}/cancel", response_model=AutomationSessionResponse)
def cancel_automation(session_id: int, db: Session = Depends(get_db)):
    session = AutomationEngine.cancel_session(db, session_id)
    return session

@router.get("/history", response_model=List[AutomationSessionResponse])
def get_session_history(db: Session = Depends(get_db)):
    sessions = db.query(AutomationSession).order_by(AutomationSession.id.desc()).all()
    return sessions

@router.get("/activities", response_model=List[ActivityResponse])
def get_activities(session_id: int = 0, db: Session = Depends(get_db)):
    query = db.query(Activity)
    if session_id > 0:
        query = query.filter(Activity.session_id == session_id)
    activities = query.order_by(Activity.timestamp.desc()).limit(50).all()
    return activities

@router.get("/{session_id}/tasks", response_model=List[AutomationTaskResponse])
def get_session_tasks(session_id: int, db: Session = Depends(get_db)):
    tasks = db.query(AutomationTask).filter(AutomationTask.session_id == session_id).all()
    return tasks
