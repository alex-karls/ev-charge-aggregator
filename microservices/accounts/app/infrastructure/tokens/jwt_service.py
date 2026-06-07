import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from ...config import validate_jwt_secret
from ...application.errors import TokenServiceError
from ...application.interfaces import TokenService


class JwtTokenService(TokenService):
    def __init__(
        self,
        secret: str | None,
        issuer: str,
        algorithm: str,
        ttl_seconds: int,
    ) -> None:
        self._secret = secret
        self._issuer = issuer
        self._algorithm = algorithm
        self._ttl_seconds = ttl_seconds

    @classmethod
    def from_env(cls) -> "JwtTokenService":
        return cls(
            secret=os.getenv("ACCOUNTS_JWT_SECRET"),
            issuer=os.getenv("ACCOUNTS_JWT_ISSUER", "accounts"),
            algorithm=os.getenv("ACCOUNTS_JWT_ALGORITHM", "HS256"),
            ttl_seconds=int(os.getenv("ACCOUNTS_JWT_TTL_SECONDS", "3600")),
        )

    def issue(
        self,
        subject: str,
        roles: list[str],
    ) -> tuple[str, dict, int]:
        try:
            validate_jwt_secret(self._secret)
        except ValueError as exc:
            raise TokenServiceError(str(exc)) from exc

        now = datetime.now(timezone.utc)
        iat = int(now.timestamp())
        exp = int((now + timedelta(seconds=self._ttl_seconds)).timestamp())
        jti = str(uuid4())

        claims: dict = {
            "iss": self._issuer,
            "sub": subject,
            "iat": iat,
            "exp": exp,
            "jti": jti,
            "roles": list(roles),
        }

        token = jwt.encode(claims, self._secret, algorithm=self._algorithm)
        return token, claims, self._ttl_seconds
