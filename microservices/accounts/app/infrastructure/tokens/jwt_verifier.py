import os

import jwt

from ...config import validate_jwt_secret
from ...application.errors import InvalidCredentials, TokenServiceError
from ...application.interfaces import TokenVerifier


class JwtTokenVerifier(TokenVerifier):
    def __init__(self, secret: str | None, issuer: str, algorithm: str) -> None:
        self._secret = secret
        self._issuer = issuer
        self._algorithm = algorithm

    @classmethod
    def from_env(cls) -> "JwtTokenVerifier":
        return cls(
            secret=os.getenv("ACCOUNTS_JWT_SECRET"),
            issuer=os.getenv("ACCOUNTS_JWT_ISSUER", "accounts"),
            algorithm=os.getenv("ACCOUNTS_JWT_ALGORITHM", "HS256"),
        )

    def verify(self, token: str) -> dict:
        try:
            validate_jwt_secret(self._secret)
        except ValueError as exc:
            raise TokenServiceError(str(exc)) from exc
        try:
            return jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],
                issuer=self._issuer,
            )
        except jwt.ExpiredSignatureError as exc:
            raise InvalidCredentials("Token expired.") from exc
        except jwt.InvalidTokenError as exc:
            raise InvalidCredentials("Invalid token.") from exc
