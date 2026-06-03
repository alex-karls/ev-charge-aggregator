from dataclasses import dataclass
from datetime import datetime

from ..enums.role import RoleName


@dataclass(frozen=True)
class UserRegisteredEvent:
    user_id: str
    email: str
    role: RoleName
    created_at: datetime

    def to_payload(self) -> dict:
        return {
            "user_id": self.user_id,
            "email": self.email,
            "role": self.role.value,
            "created_at": self.created_at.isoformat(),
        }
