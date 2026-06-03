from ..dtos import AccountResult
from ..errors import AccountAlreadyExists, EventPublishError
from ..interfaces import EventPublisher, PasswordHasher, UserRepository
from ...domain.events.user_registered import UserRegisteredEvent
from ...domain.enums.role import RoleName


class RegisterConsumerUseCase:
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
        if self._user_repo.get_by_email(email):
            raise AccountAlreadyExists("Account already exists.")

        password_hash = self._password_hasher.hash(password)
        user = self._user_repo.create(
            email=email,
            role=RoleName.consumer,
            password_hash=password_hash,
            full_name=full_name,
        )
        try:
            event = UserRegisteredEvent(
                user_id=user.user_id,
                email=user.email,
                role=user.role,
                created_at=user.created_at,
            )
            self._event_publisher.publish("accounts.user.registered", event.to_payload())
        except Exception as exc:
            raise EventPublishError("Failed to publish user registration event.") from exc
        return AccountResult(user=user, is_new=True)
