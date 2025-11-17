from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

class UserRequest(BaseModel):
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    prompt: str