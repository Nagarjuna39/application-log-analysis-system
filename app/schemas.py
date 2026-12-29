from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional

class LogEventOut(BaseModel):
    id: int
    timestamp: Optional[datetime]
    level: str
    service: Optional[str]
    message: str
    source_file: str
    fingerprint: str
    is_resolved: bool
    resolution_note: Optional[str]
    model_config = ConfigDict(from_attributes=True)

class ResolveRequest(BaseModel):
    resolution_note: str
