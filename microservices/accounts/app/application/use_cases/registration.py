from datetime import datetime

from ..dtos import AccountResult
from ..errors import AccountAlreadyExists, EventPublishError
from ..interfaces import EventPublisher, PasswordHasher, UserRepository
from ...domain.enums.role import RoleName
from ...domain.events.user_registered import UserRegisteredEvent


def register_password_account(
    user_repo: UserRepository,
    password_hasher: PasswordHasher,
    event_publisher: EventPublisher,
    *,
    email: str,
    password: str,
    role: RoleName,
    full_name: str | None,
) -> AccountResult:
    if user_repo.get_by_email(email):
        raise AccountAlreadyExists("Account already exists.")

    password_hash = password_hasher.hash(password)
    user = user_repo.create(
        email=email,
        role=role,
        password_hash=password_hash,
        full_name=full_name,
    )
    publish_user_registered(event_publisher, user.user_id, user.email, user.role, user.created_at)
    return AccountResult(user=user, is_new=True)


def publish_user_registered(
    event_publisher: EventPublisher,
    user_id: str,
    email: str,
    role: RoleName,
    created_at: datetime,
) -> None:
    try:
        event = UserRegisteredEvent(
            user_id=user_id,
            email=email,
            role=role,
            created_at=created_at,
        )
        event_publisher.publish("accounts.user.registered", event.to_payload())
    except Exception as exc:
        raise EventPublishError("Failed to publish user registration event.") from exc
