from ..dtos import AccountResult
from ..errors import Forbidden
from ..interfaces import EventPublisher, PasswordHasher, UserRepository
from ...domain.enums.role import RoleName
from .registration import register_password_account


class RegisterOperatorUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        password_hasher: PasswordHasher,
        event_publisher: EventPublisher,
        required_secret: str | None = None,
        allow_open_signup: bool = False,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._event_publisher = event_publisher
        self._required_secret = required_secret
        self._allow_open_signup = allow_open_signup

    def execute(
        self,
        email: str,
        password: str,
        full_name: str | None,
        signup_secret: str | None = None,
    ) -> AccountResult:
        if not self._required_secret and not self._allow_open_signup:
            raise Forbidden("Operator signup is disabled.")
        if self._required_secret and signup_secret != self._required_secret:
            raise Forbidden("Invalid operator signup secret.")

        return register_password_account(
            self._user_repo,
            self._password_hasher,
            self._event_publisher,
            email=email,
            role=RoleName.operator,
            password=password,
            full_name=full_name,
        )
