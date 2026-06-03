from ..dtos import AccountResult
from ..errors import EventPublishError, GoogleTokenInvalid, RoleConflict
from ..interfaces import EventPublisher, GoogleTokenVerifier, UserRepository
from ...domain.events.user_registered import UserRegisteredEvent
from ...domain.enums.role import RoleName


class GoogleConsumerAuthUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        google_verifier: GoogleTokenVerifier,
        event_publisher: EventPublisher,
    ) -> None:
        self._user_repo = user_repo
        self._google_verifier = google_verifier
        self._event_publisher = event_publisher

    def execute(self, id_token: str, email: str, full_name: str | None) -> AccountResult:
        try:
            self._google_verifier.verify(id_token=id_token, email=email)
        except GoogleTokenInvalid:
            raise
        except Exception as exc:
            raise GoogleTokenInvalid("Google token validation failed.") from exc

        user = self._user_repo.get_by_email(email)
        if user and user.role != RoleName.consumer:
            raise RoleConflict("Account exists with a different role.")

        is_new = False
        if not user:
            user = self._user_repo.create(
                email=email,
                role=RoleName.consumer,
                password_hash=None,
                full_name=full_name,
                auth_provider="google",
            )
            is_new = True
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

        return AccountResult(user=user, is_new=is_new)
