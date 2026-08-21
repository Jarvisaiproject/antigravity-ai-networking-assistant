from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.schemas.integration import IntegrationResponse
from src.services.integration_manager import IntegrationManager

router = APIRouter(prefix="/api/integrations", tags=["Integrations"])

@router.get("", response_model=List[IntegrationResponse])
def list_integrations(db: Session = Depends(get_db)):
    return IntegrationManager.get_all_integrations(db)

@router.post("/{integration_id}/disconnect")
def disconnect_integration(integration_id: int, db: Session = Depends(get_db)):
    success = IntegrationManager.disconnect_integration(db, integration_id)
    if not success:
        raise HTTPException(status_code=404, detail="Integration not found")
    return {"status": "SUCCESS", "message": "Integration disconnected safely"}
