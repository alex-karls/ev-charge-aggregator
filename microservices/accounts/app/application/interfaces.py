from typing import Iterable, Optional, Protocol

from ..domain.entities.user import User
from ..domain.enums.role import RoleName


class UserRepository(Protocol):
    def get_by_email(self, email: str) -> Optional[User]:
        ...

    def get_by_id(self, user_id: str) -> Optional[User]:
        ...

    def create(
        self,
        email: str,
        role: RoleName,
        password_hash: Optional[str],
        full_name: Optional[str] = None,
        auth_provider: Optional[str] = None,
    ) -> User:
        ...


class PasswordHasher(Protocol):
    def hash(self, raw_password: str) -> str:
        ...

    def verify(self, raw_password: str, password_hash: str) -> bool:
        ...


class TokenService(Protocol):
    def issue(
        self,
        subject: str,
        roles: Iterable[str],
        provider_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
    ) -> tuple[str, dict, int]:
        ...


class TokenVerifier(Protocol):
    def verify(self, token: str) -> dict:
        ...


class GoogleTokenVerifier(Protocol):
    def verify(self, id_token: str, email: str) -> None:
        ...


class EventPublisher(Protocol):
    def publish(self, topic: str, payload: dict) -> None:
        ...
