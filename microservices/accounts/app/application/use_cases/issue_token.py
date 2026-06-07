from ..dtos import TokenResult
from ..errors import AccountNotFound, GoogleTokenInvalid, InvalidCredentials, UnsupportedGrantType
from ..interfaces import GoogleTokenVerifier, PasswordHasher, TokenService, UserRepository


class IssueTokenUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        google_verifier: GoogleTokenVerifier,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._google_verifier = google_verifier

    def execute(
        self,
        grant_type: str,
        email: str | None,
        password: str | None,
        id_token: str | None,
    ) -> TokenResult:
        if grant_type == "password":
            if not email or not password:
                raise InvalidCredentials("Email and password are required.")
            user = self._user_repo.get_by_email(email)
            if not user or not user.password_hash:
                raise InvalidCredentials("Invalid credentials.")
            if not self._password_hasher.verify(password, user.password_hash):
                raise InvalidCredentials("Invalid credentials.")
        elif grant_type == "google":
            if not email or not id_token:
                raise InvalidCredentials("Email and id_token are required.")
            try:
                claims = self._google_verifier.verify(id_token=id_token)
            except GoogleTokenInvalid:
                raise
            except Exception as exc:
                raise GoogleTokenInvalid("Google token validation failed.") from exc
            token_email = claims.get("email")
            if not isinstance(token_email, str) or token_email.lower() != email.lower():
                raise GoogleTokenInvalid("Google token email mismatch.")
            user = self._user_repo.get_by_email(email)
            if not user:
                raise AccountNotFound("Account not found.")
        else:
            raise UnsupportedGrantType("Unsupported grant_type.")

        token, claims, ttl_seconds = self._token_service.issue(
            subject=user.user_id,
            roles=[user.role.value],
        )
        return TokenResult(access_token=token, expires_in=ttl_seconds, claims=claims)
