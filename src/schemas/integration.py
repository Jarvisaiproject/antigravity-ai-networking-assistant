from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class IntegrationPermissionResponse(BaseModel):
    id: int
    permission_name: str
    granted: bool

    class Config:
        from_attributes = True

class IntegrationResponse(BaseModel):
    id: int
    name: str
    provider: str
    is_connected: bool
    capabilities_json: List[str] = []
    last_sync: Optional[datetime] = None
    permissions: List[IntegrationPermissionResponse] = []

    class Config:
        from_attributes = True
