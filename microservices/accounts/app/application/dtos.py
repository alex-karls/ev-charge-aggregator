from dataclasses import dataclass
from typing import Any, Dict

from ..domain.entities.user import User


@dataclass
class AccountResult:
    user: User
    is_new: bool


@dataclass
class TokenResult:
    access_token: str
    expires_in: int
    claims: Dict[str, Any]


@dataclass
class AuthResult:
    user: User
    is_new: bool
    access_token: str
    expires_in: int
    claims: Dict[str, Any]
