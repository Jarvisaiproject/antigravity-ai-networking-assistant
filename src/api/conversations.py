from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import Conversation, ConversationMessage, CandidateProfile, User
from src.schemas.conversation import (
    ConversationResponse, ConversationMessageCreate, ReplyAssistantRequest
)
from src.services.ai.reply_assistant import AIReplyAssistant

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])

@router.get("", response_model=List[ConversationResponse])
def get_conversations(db: Session = Depends(get_db)):
    convs = db.query(Conversation).all()
    result = []
    for c in convs:
        cand = db.query(CandidateProfile).filter(CandidateProfile.id == c.candidate_id).first()
        result.append(ConversationResponse(
            id=c.id,
            candidate_id=c.candidate_id,
            candidate_name=cand.name if cand else "Candidate",
            candidate_role=cand.role if cand else "",
            status=c.status,
            last_interaction=c.last_interaction,
            messages=c.messages
        ))
    return result

@router.post("/{conversation_id}/message")
def add_message(conversation_id: int, payload: ConversationMessageCreate, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    msg = ConversationMessage(
        conversation_id=conv.id,
        sender=payload.sender,
        content=payload.content
    )
    db.add(msg)
    if payload.sender == "candidate":
        conv.status = "Replied"
    db.commit()
    return msg

@router.post("/reply-suggest")
def suggest_reply(payload: ReplyAssistantRequest, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    cand = db.query(CandidateProfile).filter(CandidateProfile.id == conv.candidate_id).first()
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()

    suggested_text = AIReplyAssistant.suggest_reply(
        last_received_message=payload.last_received_message,
        candidate=cand,
        preferences=user.preferences if user else None,
        tone=payload.tone or "Professional"
    )

    return {"suggested_reply": suggested_text, "candidate_id": cand.id if cand else 0}
