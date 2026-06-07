from typing import Any

from ..dtos import AuthResult
from ..errors import GoogleTokenInvalid, RoleConflict
from ..interfaces import EventPublisher, GoogleTokenVerifier, TokenService, UserRepository
from ...domain.enums.role import RoleName
from .registration import publish_user_registered


class GoogleConsumerAuthUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        google_verifier: GoogleTokenVerifier,
        token_service: TokenService,
        event_publisher: EventPublisher,
    ) -> None:
        self._user_repo = user_repo
        self._google_verifier = google_verifier
        self._token_service = token_service
        self._event_publisher = event_publisher

    def execute(self, id_token: str) -> AuthResult:
        try:
            claims = self._google_verifier.verify(id_token=id_token)
        except GoogleTokenInvalid:
            raise
        except Exception as exc:
            raise GoogleTokenInvalid("Google token validation failed.") from exc

        email = _email_from_claims(claims)
        full_name = _name_from_claims(claims)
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
            publish_user_registered(
                self._event_publisher,
                user.user_id,
                user.email,
                user.role,
                user.created_at,
            )

        token, token_claims, ttl_seconds = self._token_service.issue(
            subject=user.user_id,
            roles=[user.role.value],
        )
        return AuthResult(
            user=user,
            is_new=is_new,
            access_token=token,
            expires_in=ttl_seconds,
            claims=token_claims,
        )


def _email_from_claims(claims: dict[str, Any]) -> str:
    email = claims.get("email")
    if not isinstance(email, str) or not email.strip():
        raise GoogleTokenInvalid("Google token email is required.")
    if claims.get("email_verified") is not True:
        raise GoogleTokenInvalid("Google token email must be verified.")
    return email.strip().lower()


def _name_from_claims(claims: dict[str, Any]) -> str | None:
    name = claims.get("name")
    return name.strip() if isinstance(name, str) and name.strip() else None
