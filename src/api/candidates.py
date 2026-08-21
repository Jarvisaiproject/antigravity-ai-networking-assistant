from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import CandidateProfile, CandidateScore, SavedCandidate, User, UserPreference
from src.schemas.candidate import (
    CandidateResponse, CandidateCreate, CandidateFilterCriteria, CandidateStatusUpdate
)
from src.services.ai.matcher import AIMatchEngine

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])

@router.post("/create", response_model=CandidateResponse)
def create_candidate(payload: CandidateCreate, db: Session = Depends(get_db)):
    linkedin_url = payload.linkedin_url or f"https://www.linkedin.com/search/results/people/?keywords={payload.name.replace(' ', '%20')}"

    profile = CandidateProfile(
        name=payload.name,
        role=payload.role,
        company=payload.company,
        location=payload.location,
        country=payload.country,
        city=payload.city,
        linkedin_url=linkedin_url,
        skills=payload.skills or ["Software Engineering"],
        experience=payload.experience or "3–5 years",
        seniority=payload.seniority or "Mid-Senior",
        field=payload.field,
        industry=payload.industry,
        source="User Direct Entry"
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    pref = user.preferences if user else None

    match_data = AIMatchEngine.calculate_match(profile, pref)
    score = CandidateScore(
        candidate_id=profile.id,
        total_score=match_data["total_score"],
        field_match=match_data["field_match"],
        role_match=match_data["role_match"],
        skills_match=match_data["skills_match"],
        industry_match=match_data["industry_match"],
        experience_match=match_data["experience_match"],
        company_match=match_data["company_match"],
        location_match=match_data["location_match"],
        explanation=match_data["explanation"],
        breakdown_json=match_data["breakdown_json"]
    )
    db.add(score)
    db.commit()
    db.refresh(profile)

    return CandidateResponse(
        id=profile.id,
        name=profile.name,
        role=profile.role,
        company=profile.company,
        location=profile.location,
        country=profile.country,
        city=profile.city,
        linkedin_url=profile.linkedin_url,
        skills=profile.skills or [],
        experience=profile.experience,
        seniority=profile.seniority or "Mid-Senior",
        field=profile.field,
        industry=profile.industry,
        source=profile.source,
        created_at=profile.created_at,
        scores=profile.scores,
        saved_status="DISCOVERED",
        note=None
    )

@router.get("", response_model=List[CandidateResponse])
def get_candidates(
    field: Optional[str] = None,
    country: Optional[str] = None,
    city: Optional[str] = None,
    role: Optional[str] = None,
    experience: Optional[str] = None,
    industry: Optional[str] = None,
    company: Optional[str] = None,
    min_match_score: Optional[float] = 0.0,
    db: Session = Depends(get_db)
):
    query = db.query(CandidateProfile)

    if field and field.lower() != "any":
        query = query.filter(CandidateProfile.field.ilike(f"%{field}%"))
    if country and country.lower() != "any":
        query = query.filter(CandidateProfile.country.ilike(f"%{country}%"))
    if city and city.lower() != "any":
        query = query.filter(CandidateProfile.city.ilike(f"%{city}%"))
    if role and role.lower() != "any":
        query = query.filter(CandidateProfile.role.ilike(f"%{role}%"))
    if experience and experience.lower() != "any":
        query = query.filter(CandidateProfile.experience.ilike(f"%{experience}%"))
    if industry and industry.lower() != "any":
        query = query.filter(CandidateProfile.industry.ilike(f"%{industry}%"))
    if company and company.strip():
        query = query.filter(CandidateProfile.company.ilike(f"%{company}%"))

    candidates = query.all()
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    pref = user.preferences if user else None

    result = []
    for c in candidates:
        if not c.scores and pref:
            match_data = AIMatchEngine.calculate_match(c, pref)
            score = CandidateScore(
                candidate_id=c.id,
                total_score=match_data["total_score"],
                field_match=match_data["field_match"],
                role_match=match_data["role_match"],
                skills_match=match_data["skills_match"],
                industry_match=match_data["industry_match"],
                experience_match=match_data["experience_match"],
                company_match=match_data["company_match"],
                location_match=match_data["location_match"],
                explanation=match_data["explanation"],
                breakdown_json=match_data["breakdown_json"]
            )
            db.add(score)
            db.commit()
            db.refresh(c)

        if min_match_score and c.scores and c.scores.total_score < min_match_score:
            continue

        saved_rec = db.query(SavedCandidate).filter(
            SavedCandidate.candidate_id == c.id,
            SavedCandidate.user_id == (user.id if user else 1)
        ).first()

        cand_resp = CandidateResponse(
            id=c.id,
            name=c.name,
            role=c.role,
            company=c.company,
            location=c.location,
            country=c.country,
            city=c.city,
            linkedin_url=c.linkedin_url or f"https://www.linkedin.com/search/results/people/?keywords={c.name.replace(' ', '%20')}",
            skills=c.skills or [],
            experience=c.experience,
            seniority=c.seniority or "Mid-Senior",
            field=c.field,
            industry=c.industry,
            source=c.source or "Manual Entry",
            created_at=c.created_at,
            scores=c.scores,
            saved_status=saved_rec.status if saved_rec else "DISCOVERED",
            note=saved_rec.note if saved_rec else None
        )
        result.append(cand_resp)

    return result

@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate_by_id(candidate_id: int, db: Session = Depends(get_db)):
    c = db.query(CandidateProfile).filter(CandidateProfile.id == candidate_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Candidate not found")
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    saved_rec = db.query(SavedCandidate).filter(
        SavedCandidate.candidate_id == c.id,
        SavedCandidate.user_id == (user.id if user else 1)
    ).first()
    return CandidateResponse(
        id=c.id,
        name=c.name,
        role=c.role,
        company=c.company,
        location=c.location,
        country=c.country,
        city=c.city,
        linkedin_url=c.linkedin_url or f"https://www.linkedin.com/search/results/people/?keywords={c.name.replace(' ', '%20')}",
        skills=c.skills or [],
        experience=c.experience,
        seniority=c.seniority or "Mid-Senior",
        field=c.field,
        industry=c.industry,
        source=c.source or "Manual Entry",
        created_at=c.created_at,
        scores=c.scores,
        saved_status=saved_rec.status if saved_rec else "DISCOVERED",
        note=saved_rec.note if saved_rec else None
    )

@router.post("/{candidate_id}/status")
def update_candidate_status(candidate_id: int, payload: CandidateStatusUpdate, db: Session = Depends(get_db)):
    c = db.query(CandidateProfile).filter(CandidateProfile.id == candidate_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Candidate not found")

    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    saved = db.query(SavedCandidate).filter(
        SavedCandidate.candidate_id == c.id,
        SavedCandidate.user_id == (user.id if user else 1)
    ).first()

    if not saved:
        saved = SavedCandidate(user_id=user.id if user else 1, candidate_id=c.id, status=payload.status, note=payload.note)
        db.add(saved)
    else:
        saved.status = payload.status
        if payload.note is not None:
            saved.note = payload.note

    db.commit()
    return {"status": "SUCCESS", "candidate_id": c.id, "new_status": saved.status}

@router.delete("/clear-all")
def clear_all_candidates(db: Session = Depends(get_db)):
    """Deletes all candidate profiles and associated scores so user can start fresh with real data."""
    db.query(CandidateScore).delete()
    db.query(SavedCandidate).delete()
    count = db.query(CandidateProfile).delete()
    db.commit()
    return {"status": "SUCCESS", "message": f"Cleared {count} candidate records."}

@router.delete("/{candidate_id}")
def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    db.query(CandidateScore).filter(CandidateScore.candidate_id == candidate_id).delete()
    db.query(SavedCandidate).filter(SavedCandidate.candidate_id == candidate_id).delete()
    candidate = db.query(CandidateProfile).filter(CandidateProfile.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    db.delete(candidate)
    db.commit()
    return {"status": "SUCCESS", "deleted_id": candidate_id}

