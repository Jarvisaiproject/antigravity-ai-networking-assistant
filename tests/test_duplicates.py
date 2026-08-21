import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, CandidateProfile
from src.services.csv_importer import CSVImporterService

engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_csv_duplicate_detection():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        db.add(CandidateProfile(
            name="Rahul Sharma", role="Software Engineer", company="XYZ Tech",
            location="Berlin", country="Germany", city="Berlin",
            skills=["Python"], experience="3–5 years", field="AI", industry="AI"
        ))
        db.commit()

        csv_content = """name,role,company,location,skills,field
Rahul Sharma,Software Engineer,XYZ Tech,Berlin,Python,AI
Elena Rostova,Senior AI Architect,Aleph Alpha,Munich,PyTorch,AI"""

        res = CSVImporterService.validate_and_preview(db, csv_content)
        assert res["valid"] is True
        assert res["duplicate_count"] == 1
        assert res["valid_count"] == 1
        assert res["duplicates"][0]["candidate"]["name"] == "Rahul Sharma"
    finally:
        db.close()
