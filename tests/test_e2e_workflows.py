import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database.seed import seed_database

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    seed_database()

def test_manual_mode_e2e_workflow():
    # 1. Health check
    res = client.get("/health")
    assert res.status_code == 200

    # 2. Get User Profile
    res = client.get("/api/auth/me")
    assert res.status_code == 200

    # Create a test candidate profile
    cand_payload = {
        "name": "Test Candidate",
        "role": "AI Engineer",
        "company": "AI Lab",
        "location": "Berlin, Germany",
        "country": "Germany",
        "city": "Berlin",
        "field": "AI",
        "industry": "Artificial Intelligence",
        "skills": ["Python", "AI"],
        "experience": "3–5 years"
    }
    create_res = client.post("/api/candidates/create", json=cand_payload)
    assert create_res.status_code == 200

    # 3. Discover Candidates
    res = client.get("/api/candidates?field=AI")
    assert res.status_code == 200
    candidates = res.json()
    assert len(candidates) > 0
    candidate_id = candidates[0]["id"]

    # 4. Generate Message
    res = client.post("/api/messages/generate", json={"candidate_id": candidate_id, "tone": "Professional"})
    assert res.status_code == 200
    draft = res.json()
    assert "draft" in draft["status"].lower() or "marked" in draft["status"].lower()

    # 5. Approve Message
    res = client.post("/api/messages/approve", json={"draft_id": draft["id"], "approved": True})
    assert res.status_code == 200
    assert res.json()["external_action_required"] is True

    # 6. Mark as Sent
    res = client.post(f"/api/messages/{draft['id']}/mark-sent")
    assert res.status_code == 200
    assert res.json()["status"] == "MARKED_SENT"

    # 7. Check Analytics
    res = client.get("/api/analytics/summary")
    assert res.status_code == 200
    assert res.json()["messages_marked_sent"] >= 1

def test_automate_mode_e2e_workflow():
    # Create candidate for automate mode
    cand_payload = {
        "name": "Automate Candidate",
        "role": "AI Engineer",
        "company": "XYZ Lab",
        "location": "Munich, Germany",
        "country": "Germany",
        "city": "Munich",
        "field": "AI",
        "industry": "Artificial Intelligence",
        "skills": ["Python", "Machine Learning"],
        "experience": "3–5 years"
    }
    create_res = client.post("/api/candidates/create", json=cand_payload)
    assert create_res.status_code == 200

    # 1. Start Automation Session
    payload = {
        "criteria": {"field": "AI", "country": "Germany", "min_match_score": 50},
        "settings": {"analyze_candidates": True}
    }
    res = client.post("/api/automation/start", json=payload)
    assert res.status_code == 200
    session = res.json()
    session_id = session["id"]

    # 2. Execute Step
    res = client.post(f"/api/automation/{session_id}/step")
    assert res.status_code == 200

    # 3. Pause
    res = client.post(f"/api/automation/{session_id}/pause")
    assert res.status_code == 200
    assert res.json()["status"] == "PAUSED"

    # 4. Resume
    res = client.post(f"/api/automation/{session_id}/resume")
    assert res.status_code == 200
    assert res.json()["status"] == "RUNNING"

    # 5. Cancel
    res = client.post(f"/api/automation/{session_id}/cancel")
    assert res.status_code == 200
    assert res.json()["status"] == "CANCELLED"
