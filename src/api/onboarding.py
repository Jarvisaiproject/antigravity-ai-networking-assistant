from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import User, UserPreference, NetworkingGoal
from src.schemas.user import UserPreferenceCreate, UserPreferenceResponse

router = APIRouter(prefix="/api/onboarding", tags=["Onboarding"])

@router.post("/preferences", response_model=UserPreferenceResponse)
def save_onboarding_preferences(payload: UserPreferenceCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    if not user:
        user = User(email="user@antigravity.ai", password_hash="hashed_secret_pass_2026")
        db.add(user)
        db.commit()

    pref = db.query(UserPreference).filter(UserPreference.user_id == user.id).first()
    if not pref:
        pref = UserPreference(user_id=user.id)

    pref.name = payload.name
    pref.current_role = payload.current_role
    pref.experience_level = payload.experience_level
    pref.skills = payload.skills
    pref.industry = payload.industry
    pref.country = payload.country
    pref.city = payload.city
    pref.user_linkedin_url = payload.user_linkedin_url
    pref.career_interests = payload.career_interests
    pref.preferred_communication_style = payload.preferred_communication_style or "Professional"
    pref.target_roles = payload.target_roles
    pref.target_companies = payload.target_companies

    # Sync networking goals
    db.query(NetworkingGoal).filter(NetworkingGoal.user_id == user.id).delete()
    for g in payload.goals:
        db.add(NetworkingGoal(user_id=user.id, goal_name=g))

    db.add(pref)
    db.commit()
    db.refresh(pref)
    return pref

@router.get("/preferences", response_model=UserPreferenceResponse)
def get_onboarding_preferences(db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    if not user or not user.preferences:
        raise HTTPException(status_code=404, detail="Preferences not found. Please complete onboarding.")
    return user.preferences
