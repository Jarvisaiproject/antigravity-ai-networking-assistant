import datetime
import time
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from src.database.models import (
    AutomationSession, AutomationTask, CandidateProfile, UserPreference, Activity
)
from src.services.automation.queue import TaskQueue
from src.services.automation.executor import TaskExecutor

class AutomationEngine:
    """
    Master coordinator for AUTOMATE mode sessions.
    Manages session state lifecycle, task queuing, execution loops, pause/resume mechanics,
    cancellation handlers, and limit enforcement.
    """

    @classmethod
    def start_session(
        cls,
        db: Session,
        criteria: dict,
        settings: dict,
        limits: dict,
        user_pref: UserPreference
    ) -> AutomationSession:
        # Create new session in STARTING state
        session = AutomationSession(
            status="STARTING",
            criteria_json=criteria,
            settings_json=settings,
            current_task_description="Building autonomous candidate task pipeline",
            started_at=datetime.datetime.utcnow()
        )
        db.add(session)
        db.commit()
        db.refresh(session)

        # Log session start
        db.add(Activity(
            session_id=session.id,
            icon="🚀",
            action_type="SESSION_STARTED",
            message=f"Automation Session #{session.id} initialized for field '{criteria.get('field', 'AI')}' in {criteria.get('country', 'Germany')}."
        ))
        db.commit()

        # Build task queue based on available candidate data matching criteria
        candidates = db.query(CandidateProfile).all() # Filter eligible candidates
        total = 0
        for c in candidates:
            # Enqueue task per candidate
            TaskQueue.enqueue_task(
                db=db,
                session_id=session.id,
                task_type="ANALYZE_AND_SCORE_CANDIDATE",
                candidate_id=c.id
            )
            total += 1

        session.total_tasks = total
        session.status = "RUNNING"
        session.current_task_description = f"Autonomous analysis queue initialized with {total} tasks"
        db.commit()

        return session

    @classmethod
    def process_next_step(cls, db: Session, session_id: int, user_pref: UserPreference) -> Dict[str, Any]:
        session = db.query(AutomationSession).filter(AutomationSession.id == session_id).first()
        if not session:
            return {"status": "ERROR", "message": "Session not found"}

        if session.status in ["PAUSED", "CANCELLED", "CANCELLING", "COMPLETED", "ERROR"]:
            return {
                "status": session.status,
                "current_task": session.current_task_description,
                "progress": session.current_progress_percent
            }

        # Check usage limits
        max_requests = session.criteria_json.get("max_ai_requests", 500)
        max_candidates = session.criteria_json.get("max_candidates", 100)
        
        if session.candidates_processed >= max_candidates:
            session.status = "COMPLETED"
            session.completed_at = datetime.datetime.utcnow()
            session.current_task_description = f"Completed: Configured candidate limit ({max_candidates}) reached."
            session.current_progress_percent = 100.0
            db.add(Activity(
                session_id=session.id,
                icon="🏁",
                action_type="LIMIT_REACHED",
                message=f"Session #{session.id} completed after processing {session.candidates_processed} candidates."
            ))
            db.commit()
            return {"status": "COMPLETED", "message": "Max candidates limit reached"}

        # Fetch next pending task
        next_task = TaskQueue.fetch_next_pending(db, session_id)
        if not next_task:
            # Session completed naturally
            session.status = "COMPLETED"
            session.completed_at = datetime.datetime.utcnow()
            session.current_task_description = "Automation session completed successfully!"
            session.current_progress_percent = 100.0
            db.add(Activity(
                session_id=session.id,
                icon="✅",
                action_type="SESSION_COMPLETED",
                message=f"Automation Session #{session.id} successfully completed all {session.total_tasks} tasks."
            ))
            db.commit()
            return {"status": "COMPLETED", "message": "All tasks completed"}

        # Execute task
        cand = db.query(CandidateProfile).filter(CandidateProfile.id == next_task.candidate_id).first()
        cand_name = cand.name if cand else f"Candidate #{next_task.candidate_id}"
        session.current_task_description = f"Analyzing candidate {cand_name}"
        
        TaskExecutor.execute_task(db, next_task, session, user_pref)

        # Update progress percent
        if session.total_tasks > 0:
            session.current_progress_percent = round((session.completed_tasks / session.total_tasks) * 100.0, 1)

        db.commit()
        return {
            "status": session.status,
            "current_task": session.current_task_description,
            "progress": session.current_progress_percent,
            "candidates_processed": session.candidates_processed,
            "candidates_saved": session.candidates_saved,
            "messages_generated": session.messages_generated
        }

    @classmethod
    def pause_session(cls, db: Session, session_id: int) -> AutomationSession:
        session = db.query(AutomationSession).filter(AutomationSession.id == session_id).first()
        if session and session.status == "RUNNING":
            session.status = "PAUSED"
            session.current_task_description = "Automation safely paused by user"
            db.add(Activity(
                session_id=session.id,
                icon="⏸️",
                action_type="SESSION_PAUSED",
                message=f"Automation Session #{session.id} paused by user. State persisted."
            ))
            db.commit()
        return session

    @classmethod
    def resume_session(cls, db: Session, session_id: int) -> AutomationSession:
        session = db.query(AutomationSession).filter(AutomationSession.id == session_id).first()
        if session and session.status == "PAUSED":
            session.status = "RUNNING"
            session.current_task_description = "Resuming pending autonomous tasks"
            db.add(Activity(
                session_id=session.id,
                icon="▶️",
                action_type="SESSION_RESUMED",
                message=f"Automation Session #{session.id} resumed from saved state."
            ))
            db.commit()
        return session

    @classmethod
    def cancel_session(cls, db: Session, session_id: int) -> AutomationSession:
        session = db.query(AutomationSession).filter(AutomationSession.id == session_id).first()
        if session:
            session.status = "CANCELLING"
            db.commit()

            # Mark all remaining PENDING tasks as CANCELLED
            pending_tasks = db.query(AutomationTask).filter(
                AutomationTask.session_id == session_id,
                AutomationTask.status == "PENDING"
            ).all()
            for t in pending_tasks:
                t.status = "CANCELLED"
            
            session.status = "CANCELLED"
            session.completed_at = datetime.datetime.utcnow()
            session.current_task_description = "Automation cancelled. All completed work saved."
            db.add(Activity(
                session_id=session.id,
                icon="🛑",
                action_type="SESSION_CANCELLED",
                message=f"Automation Session #{session.id} cancelled. State persisted successfully."
            ))
            db.commit()
        return session
