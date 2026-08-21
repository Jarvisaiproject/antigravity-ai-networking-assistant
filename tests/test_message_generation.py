import pytest
from src.database.models import CandidateProfile, UserPreference
from src.services.ai.generator import AIMessageGenerator

def test_message_generation_tones():
    cand = CandidateProfile(
        name="Rahul Sharma", role="Software Engineer", company="XYZ Tech",
        location="Berlin", country="Germany", city="Berlin",
        skills=["Python", "FastAPI"], experience="3–5 years", field="AI / Machine Learning", industry="AI"
    )

    pref = UserPreference(name="Alex", skills=["Python", "FastAPI"])

    msg_shorter = AIMessageGenerator.generate_message(cand, pref, tone="Shorter")
    msg_casual = AIMessageGenerator.generate_message(cand, pref, tone="More Casual")
    msg_prof = AIMessageGenerator.generate_message(cand, pref, tone="More Professional")

    assert "Rahul" in msg_shorter
    assert "connect" in msg_shorter.lower()
    assert len(msg_shorter) < len(msg_prof)
    assert "Python" in msg_prof or "AI" in msg_prof
