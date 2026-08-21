import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models import AutomationTask, AutomationSession

class TaskQueue:
    """
    Persistent task queue for autonomous AI operations.
    Supports task enqueueing, status polling, and state persistence.
    """

    @staticmethod
    def enqueue_task(
        db: Session,
        session_id: int,
        task_type: str,
        candidate_id: Optional[int] = None,
        metadata: Optional[dict] = None
    ) -> AutomationTask:
        task = AutomationTask(
            session_id=session_id,
            task_type=task_type,
            candidate_id=candidate_id,
            status="PENDING",
            created_at=datetime.datetime.utcnow(),
            result_json=metadata
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def fetch_next_pending(db: Session, session_id: int) -> Optional[AutomationTask]:
        return db.query(AutomationTask).filter(
            AutomationTask.session_id == session_id,
            AutomationTask.status == "PENDING"
        ).order_by(AutomationTask.id.asc()).first()

    @staticmethod
    def mark_running(db: Session, task: AutomationTask) -> AutomationTask:
        task.status = "RUNNING"
        task.started_at = datetime.datetime.utcnow()
        db.commit()
        return task

    @staticmethod
    def mark_completed(db: Session, task: AutomationTask, result: Optional[dict] = None) -> AutomationTask:
        task.status = "COMPLETED"
        task.completed_at = datetime.datetime.utcnow()
        if result:
            task.result_json = result
        db.commit()
        return task

    @staticmethod
    def mark_failed(db: Session, task: AutomationTask, error_msg: str) -> AutomationTask:
        task.status = "FAILED"
        task.completed_at = datetime.datetime.utcnow()
        task.error_message = error_msg
        db.commit()
        return task
