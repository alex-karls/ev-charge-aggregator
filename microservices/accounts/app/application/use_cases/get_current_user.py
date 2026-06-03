from ..errors import AccountNotFound, Forbidden, InvalidCredentials
from ..interfaces import TokenVerifier, UserRepository
from ...domain.entities.user import User
from ...domain.enums.role import RoleName


class GetCurrentUserUseCase:
    def __init__(self, user_repo: UserRepository, token_verifier: TokenVerifier) -> None:
        self._user_repo = user_repo
        self._token_verifier = token_verifier

    def execute(self, token: str, required_role: RoleName | None = None) -> User:
        if not token:
            raise InvalidCredentials("Missing token.")
        claims = self._token_verifier.verify(token)
        subject = claims.get("sub")
        if not subject:
            raise InvalidCredentials("Token subject is missing.")

        user = self._user_repo.get_by_id(subject)
        if not user:
            raise AccountNotFound("Account not found.")

        if required_role and user.role != required_role:
            raise Forbidden("Insufficient role.")

        return user
