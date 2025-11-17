from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

class Session(BaseModel):
    session_id: str
    user_id: str
    created_at: datetime = datetime.utcnow()
    last_active: datetime = datetime.utcnow()