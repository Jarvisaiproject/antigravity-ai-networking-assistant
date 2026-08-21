from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import FollowUp, CandidateProfile
from src.schemas.followup import FollowUpResponse, FollowUpCreate

router = APIRouter(prefix="/api/followups", tags=["Follow-ups"])

@router.get("", response_model=List[FollowUpResponse])
def get_followups(db: Session = Depends(get_db)):
    fups = db.query(FollowUp).all()
    result = []
    for f in fups:
        cand = db.query(CandidateProfile).filter(CandidateProfile.id == f.candidate_id).first()
        result.append(FollowUpResponse(
            id=f.id,
            candidate_id=f.candidate_id,
            candidate_name=cand.name if cand else "Candidate",
            candidate_role=cand.role if cand else "",
            last_contact_date=f.last_contact_date,
            followup_date=f.followup_date,
            reason=f.reason,
            suggested_message=f.suggested_message,
            status=f.status
        ))
    return result

@router.post("", response_model=FollowUpResponse)
def create_followup(payload: FollowUpCreate, db: Session = Depends(get_db)):
    fup = FollowUp(
        candidate_id=payload.candidate_id,
        followup_date=payload.followup_date,
        reason=payload.reason,
        suggested_message=payload.suggested_message,
        status="Waiting for response"
    )
    db.add(fup)
    db.commit()
    db.refresh(fup)
    cand = db.query(CandidateProfile).filter(CandidateProfile.id == fup.candidate_id).first()
    return FollowUpResponse(
        id=fup.id,
        candidate_id=fup.candidate_id,
        candidate_name=cand.name if cand else "",
        candidate_role=cand.role if cand else "",
        last_contact_date=fup.last_contact_date,
        followup_date=fup.followup_date,
        reason=fup.reason,
        suggested_message=fup.suggested_message,
        status=fup.status
    )
