import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, AutomationSession, UserPreference, CandidateProfile
from src.services.automation.engine import AutomationEngine

engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_automation_pause_resume_cancel():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        user_pref = UserPreference(name="Alex", skills=["Python"])
        db.add(CandidateProfile(name="Test Candidate", role="Dev", company="Co", location="Berlin", country="Germany", city="Berlin", skills=["Python"], experience="3", field="AI", industry="AI"))
        db.commit()

        session = AutomationEngine.start_session(
            db, criteria={"field": "AI"}, settings={"analyze_candidates": True}, limits={}, user_pref=user_pref
        )

        assert session.status == "RUNNING"

        # 1. Test Pause
        paused = AutomationEngine.pause_session(db, session.id)
        assert paused.status == "PAUSED"

        # 2. Test Resume
        resumed = AutomationEngine.resume_session(db, session.id)
        assert resumed.status == "RUNNING"

        # 3. Test Cancel
        cancelled = AutomationEngine.cancel_session(db, session.id)
        assert cancelled.status == "CANCELLED"
    finally:
        db.close()
