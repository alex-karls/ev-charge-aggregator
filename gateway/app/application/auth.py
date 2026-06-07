from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import jwt
from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer

from app.config import GatewaySettings
from app.infrastructure.errors import GatewayError


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/signin", auto_error=False)


@dataclass(frozen=True, slots=True)
class AuthenticatedUser:
    user_id: str
    roles: tuple[str, ...]
    claims: dict

    def has_any_role(self, allowed_roles: Iterable[str]) -> bool:
        return bool(set(self.roles).intersection(set(allowed_roles)))


def _settings_from_request(request: Request) -> GatewaySettings:
    return request.app.state.settings


def decode_token(token: str, settings: GatewaySettings) -> AuthenticatedUser:
    if not settings.jwt_secret:
        raise GatewayError(
            status_code=500,
            code="AUTH_CONFIGURATION_ERROR",
            message="JWT validation is not configured.",
        )

    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
        )
    except jwt.ExpiredSignatureError as exc:
        raise GatewayError(
            status_code=401,
            code="TOKEN_EXPIRED",
            message="Token expired.",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise GatewayError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Invalid token.",
        ) from exc

    subject = claims.get("sub")
    roles = claims.get("roles")
    if not isinstance(subject, str) or not subject:
        raise GatewayError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Token is missing subject.",
        )
    if not isinstance(roles, list) or not all(isinstance(role, str) for role in roles):
        raise GatewayError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Token is missing roles.",
        )
    return AuthenticatedUser(user_id=subject, roles=tuple(roles), claims=claims)


async def require_user(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
) -> AuthenticatedUser:
    if token is None:
        raise GatewayError(
            status_code=401,
            code="AUTHENTICATION_REQUIRED",
            message="Bearer token required.",
        )
    user = decode_token(token, _settings_from_request(request))
    request.state.user_id = user.user_id
    request.state.user_roles = user.roles
    return user


def require_roles(*allowed_roles: str):
    async def dependency(user: AuthenticatedUser = Depends(require_user)) -> AuthenticatedUser:
        if not user.has_any_role(allowed_roles):
            raise GatewayError(
                status_code=403,
                code="FORBIDDEN",
                message="User role is not allowed for this route.",
            )
        return user

    return dependency
