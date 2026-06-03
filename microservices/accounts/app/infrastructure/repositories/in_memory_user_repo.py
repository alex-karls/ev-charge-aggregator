from typing import Dict, Optional
from uuid import uuid4

from ...domain.entities.user import User
from ...domain.enums.role import RoleName
from ..time import now_local


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users_by_email: Dict[str, User] = {}
        self._users_by_id: Dict[str, User] = {}

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    def get_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(self._normalize_email(email))

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self._users_by_id.get(user_id)

    def create(
        self,
        email: str,
        role: RoleName,
        password_hash: Optional[str],
        full_name: Optional[str] = None,
        auth_provider: Optional[str] = None,
    ) -> User:
        user = User(
            user_id=f"usr_{uuid4().hex}",
            email=self._normalize_email(email),
            role=role,
            password_hash=password_hash,
            full_name=full_name,
            created_at=now_local(),
            auth_provider=auth_provider,
        )
        self._users_by_email[user.email] = user
        self._users_by_id[user.user_id] = user
        return user
