from ..dtos import AccountResult
from ..interfaces import EventPublisher, PasswordHasher, UserRepository
from ...domain.enums.role import RoleName
from .registration import register_password_account


class RegisterProviderUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        password_hasher: PasswordHasher,
        event_publisher: EventPublisher,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._event_publisher = event_publisher

    def execute(self, email: str, password: str, full_name: str | None) -> AccountResult:
        return register_password_account(
            self._user_repo,
            self._password_hasher,
            self._event_publisher,
            email=email,
            role=RoleName.provider,
            password=password,
            full_name=full_name,
        )
