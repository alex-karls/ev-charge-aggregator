from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from .common import RoleName


class UserProfile(BaseModel):
    user_id: str
    email: EmailStr
    role: RoleName
    full_name: Optional[str] = None
    created_at: datetime


class UserMeResponse(UserProfile):
    pass


__all__ = ["UserProfile", "UserMeResponse"]
