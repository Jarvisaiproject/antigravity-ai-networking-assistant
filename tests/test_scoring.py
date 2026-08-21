import pytest
from src.database.models import CandidateProfile, UserPreference
from src.services.ai.matcher import AIMatchEngine

def test_match_engine_scoring():
    pref = UserPreference(
        name="Alex Vance",
        current_role="AI Software Engineer",
        experience_level="3–5 years",
        skills=["Python", "AI", "FastAPI"],
        industry="Artificial Intelligence",
        country="Germany",
        city="Berlin"
    )

    candidate = CandidateProfile(
        name="Rahul Sharma",
        role="Software Engineer @ XYZ",
        company="XYZ Tech",
        location="Berlin, Germany",
        country="Germany",
        city="Berlin",
        skills=["Python", "AI", "FastAPI"],
        experience="3–5 years",
        field="AI / Machine Learning",
        industry="Artificial Intelligence"
    )

    match_result = AIMatchEngine.calculate_match(candidate, pref)

    assert match_result["total_score"] >= 80.0
    assert match_result["skills_match"] == 100.0
    assert match_result["location_match"] == 100.0
    assert "Rahul Sharma" in match_result["explanation"]
