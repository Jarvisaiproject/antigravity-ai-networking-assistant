import datetime
import httpx
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import User, UserPreference, Integration, IntegrationPermission
from src.schemas.user import UserResponse
from src.config import settings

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

@router.get("/linkedin/login")
def linkedin_login():
    """Redirects the user to official LinkedIn OAuth consent screen."""
    if not settings.LINKEDIN_CLIENT_ID or not settings.LINKEDIN_CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="LinkedIn API credentials not configured in .env")
    
    auth_url = (
        f"https://www.linkedin.com/oauth/v2/authorization"
        f"?response_type=code"
        f"&client_id={settings.LINKEDIN_CLIENT_ID}"
        f"&redirect_uri={settings.LINKEDIN_REDIRECT_URI}"
        f"&scope=openid%20profile%20email"
        f"&state=antigravity_oauth_state"
    )
    return RedirectResponse(url=auth_url)

@router.get("/linkedin/callback")
async def linkedin_callback(
    code: str = Query(None),
    error: str = Query(None),
    error_description: str = Query(None),
    state: str = Query(None),
    db: Session = Depends(get_db)
):
    """Handles OAuth 2.0 callback from LinkedIn."""
    if error:
        return RedirectResponse(url=f"/?linkedin_status=error&msg={error_description or error}")
    
    if not code:
        return RedirectResponse(url="/?linkedin_status=error&msg=No+authorization+code+provided")

    try:
        # Exchange authorization code for Access Token
        token_url = "https://www.linkedin.com/oauth/v2/accessToken"
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
            "client_id": settings.LINKEDIN_CLIENT_ID,
            "client_secret": settings.LINKEDIN_CLIENT_SECRET,
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        async with httpx.AsyncClient() as client:
            resp = await client.post(token_url, data=data, headers=headers, timeout=15.0)
            if resp.status_code != 200:
                return RedirectResponse(url=f"/?linkedin_status=error&msg=Token+exchange+failed")

            token_data = resp.json()
            access_token = token_data.get("access_token")

        # Update or create LinkedIn Integration record in DB
        integration = db.query(Integration).filter(Integration.provider == "Official LinkedIn Developer API (OAuth 2.0)").first()
        if not integration:
            integration = Integration(
                name="LinkedIn Developer API (OAuth 2.0)",
                provider="Official LinkedIn Developer API (OAuth 2.0)",
                is_connected=True,
                capabilities_json=["Official Profile Ingestion", "OIDC Authentication", "Post Management"],
                last_sync=datetime.datetime.utcnow()
            )
            db.add(integration)
            db.commit()
            db.refresh(integration)
            
            p1 = IntegrationPermission(integration_id=integration.id, permission_name="openid", granted=True)
            p2 = IntegrationPermission(integration_id=integration.id, permission_name="profile", granted=True)
            p3 = IntegrationPermission(integration_id=integration.id, permission_name="email", granted=True)
            db.add_all([p1, p2, p3])
            db.commit()
        else:
            integration.is_connected = True
            integration.last_sync = datetime.datetime.utcnow()
            db.commit()

        return RedirectResponse(url="/?linkedin_status=connected")
    except Exception as e:
        return RedirectResponse(url=f"/?linkedin_status=error&msg={str(e)}")

