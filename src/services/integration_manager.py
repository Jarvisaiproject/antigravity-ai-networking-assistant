from typing import List, Dict, Any
from sqlalchemy.orm import Session
from src.database.models import Integration, IntegrationPermission

class IntegrationManager:
    """
    Manages official integrations and enforces security boundaries.
    Only exposes actions supported by connected integrations.
    """

    @classmethod
    def get_all_integrations(cls, db: Session) -> List[Dict[str, Any]]:
        integrations = db.query(Integration).all()
        result = []
        for i in integrations:
            permissions = db.query(IntegrationPermission).filter(
                IntegrationPermission.integration_id == i.id
            ).all()
            result.append({
                "id": i.id,
                "name": i.name,
                "provider": i.provider,
                "is_connected": i.is_connected,
                "capabilities": i.capabilities_json,
                "last_sync": i.last_sync.isoformat() if i.last_sync else None,
                "permissions": [{"name": p.permission_name, "granted": p.granted} for p in permissions]
            })
        return result

    @classmethod
    def disconnect_integration(cls, db: Session, integration_id: int) -> bool:
        integration = db.query(Integration).filter(Integration.id == integration_id).first()
        if integration:
            integration.is_connected = False
            db.commit()
            return True
        return False
