from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.schemas.integration import IntegrationResponse
from src.services.integration_manager import IntegrationManager
from src.config import settings

router = APIRouter(prefix="/api/integrations", tags=["Integrations"])

class LinkedInCredentialsConfig(BaseModel):
    client_id: str
    client_secret: str
    redirect_uri: Optional[str] = "http://127.0.0.1:8000/api/auth/linkedin/callback"

@router.get("", response_model=List[IntegrationResponse])
def list_integrations(db: Session = Depends(get_db)):
    return IntegrationManager.get_all_integrations(db)

@router.get("/linkedin/status")
def get_linkedin_integration_status():
    is_configured = bool(settings.LINKEDIN_CLIENT_ID and settings.LINKEDIN_CLIENT_SECRET)
    return {
        "provider": "Official LinkedIn Developer API (OAuth 2.0)",
        "is_configured": is_configured,
        "client_id_configured": bool(settings.LINKEDIN_CLIENT_ID),
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
        "auth_url": f"https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id={settings.LINKEDIN_CLIENT_ID}&redirect_uri={settings.LINKEDIN_REDIRECT_URI}&scope=openid%20profile%20email" if is_configured else None
    }

@router.post("/linkedin/credentials")
def configure_linkedin_credentials(payload: LinkedInCredentialsConfig):
    settings.LINKEDIN_CLIENT_ID = payload.client_id
    settings.LINKEDIN_CLIENT_SECRET = payload.client_secret
    if payload.redirect_uri:
        settings.LINKEDIN_REDIRECT_URI = payload.redirect_uri

    return {
        "status": "SUCCESS",
        "message": "LinkedIn Developer API Credentials configured successfully!",
        "client_id": payload.client_id,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI
    }

@router.post("/{integration_id}/disconnect")
def disconnect_integration(integration_id: int, db: Session = Depends(get_db)):
    success = IntegrationManager.disconnect_integration(db, integration_id)
    if not success:
        raise HTTPException(status_code=404, detail="Integration not found")
    return {"status": "SUCCESS", "message": "Integration disconnected safely"}
