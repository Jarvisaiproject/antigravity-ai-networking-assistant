from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import User, UserPreference
from src.schemas.user import UserResponse

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.get("/me", response_model=UserResponse)
def get_current_user(db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    if not user:
        # Auto-create active user if missing
        user = User(email="user@antigravity.ai", password_hash="hashed_secret_pass_2026")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
