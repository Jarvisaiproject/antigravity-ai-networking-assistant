import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, CandidateProfile
from src.database.seed import seed_database

engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_candidate_filtering():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        db.add(CandidateProfile(
            name="Test Engineer", role="Software Engineer", company="TechCorp",
            location="Berlin, Germany", country="Germany", city="Berlin",
            skills=["Python"], experience="3–5 years", field="Software Development", industry="Tech"
        ))
        db.commit()

        candidates = db.query(CandidateProfile).filter(CandidateProfile.country == "Germany").all()
        assert len(candidates) == 1
        assert candidates[0].name == "Test Engineer"
    finally:
        db.close()
