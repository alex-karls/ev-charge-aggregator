from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ..enums.role import RoleName


@dataclass
class User:
    user_id: str
    email: str
    role: RoleName
    password_hash: Optional[str]
    full_name: Optional[str]
    created_at: datetime
    auth_provider: Optional[str] = None
