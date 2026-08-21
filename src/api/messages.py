from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import MessageDraft, CandidateProfile, User, SavedCandidate
from src.schemas.message import MessageGenerateRequest, MessageDraftResponse, MessageApprovalRequest
from src.services.ai.generator import AIMessageGenerator

router = APIRouter(prefix="/api/messages", tags=["Messages"])

@router.post("/generate", response_model=MessageDraftResponse)
def generate_candidate_message(payload: MessageGenerateRequest, db: Session = Depends(get_db)):
    candidate = db.query(CandidateProfile).filter(CandidateProfile.id == payload.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate profile not found")

    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    pref = user.preferences if user else None

    text = AIMessageGenerator.generate_message(
        candidate=candidate,
        preferences=pref,
        tone=payload.tone or "Professional",
        custom_instruction=payload.custom_instruction
    )

    draft = MessageDraft(
        candidate_id=candidate.id,
        text=text,
        tone=payload.tone or "Professional",
        status="DRAFT"
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft

@router.post("/approve")
def approve_or_reject_message(payload: MessageApprovalRequest, db: Session = Depends(get_db)):
    draft = db.query(MessageDraft).filter(MessageDraft.id == payload.draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Message draft not found")

    if payload.edited_text:
        draft.text = payload.edited_text

    if payload.approved:
        draft.status = "APPROVED"
        # Update candidate pipeline status to APPROVED
        user = db.query(User).filter(User.email == "user@antigravity.ai").first()
        saved = db.query(SavedCandidate).filter(
            SavedCandidate.candidate_id == draft.candidate_id,
            SavedCandidate.user_id == (user.id if user else 1)
        ).first()
        if saved:
            saved.status = "APPROVED"
        db.commit()

        return {
            "status": "APPROVED",
            "message": draft.text,
            "external_action_required": True,
            "user_action_notice": "USER ACTION REQUIRED: Open supported external networking workflow and send the message yourself.",
            "draft_id": draft.id
        }
    else:
        draft.status = "REJECTED"
        db.commit()
        return {"status": "REJECTED", "draft_id": draft.id}

@router.post("/{draft_id}/mark-sent")
def mark_message_as_sent(draft_id: int, db: Session = Depends(get_db)):
    draft = db.query(MessageDraft).filter(MessageDraft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Message draft not found")

    draft.status = "MARKED_SENT"

    # Move candidate pipeline status to CONTACTED
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    saved = db.query(SavedCandidate).filter(
        SavedCandidate.candidate_id == draft.candidate_id,
        SavedCandidate.user_id == (user.id if user else 1)
    ).first()
    if not saved:
        saved = SavedCandidate(user_id=user.id if user else 1, candidate_id=draft.candidate_id, status="CONTACTED")
        db.add(saved)
    else:
        saved.status = "CONTACTED"

    db.commit()
    return {"status": "MARKED_SENT", "candidate_id": draft.candidate_id}
