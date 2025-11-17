from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

class User(BaseModel):
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    created_at: datetime = datetime.utcnow()
