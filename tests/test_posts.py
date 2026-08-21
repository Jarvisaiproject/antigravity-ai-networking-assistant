import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database.session import SessionLocal, Base, engine

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    db.close()

def test_generate_linkedin_post():
    response = client.post(
        "/api/posts/generate",
        json={
            "topic": "Scaling FastAPI AI Microservices",
            "post_type": "Tech Insight",
            "tone": "Insightful"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["topic"] == "Scaling FastAPI AI Microservices"
    assert "FastAPI" in data["content"]
    assert data["status"] == "DRAFT"
    assert data["composer_url"] == "https://www.linkedin.com/feed/?shareActive=true"

def test_get_linkedin_posts():
    response = client.get("/api/posts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_publish_linkedin_post():
    gen_resp = client.post(
        "/api/posts/generate",
        json={
            "topic": "Project Showcase: AI Assistant",
            "post_type": "Project Showcase",
            "tone": "Insightful"
        }
    )
    post_id = gen_resp.json()["id"]

    pub_resp = client.post(f"/api/posts/{post_id}/publish")
    assert pub_resp.status_code == 200
    assert pub_resp.json()["status"] == "PUBLISHED"
