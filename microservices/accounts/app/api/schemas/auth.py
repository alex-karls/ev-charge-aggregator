from typing import List, Optional

from pydantic import BaseModel


class TokenClaims(BaseModel):
    iss: str
    sub: str
    iat: int
    exp: int
    jti: str
    roles: List[str]
    provider_id: Optional[str] = None
    tenant_id: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "iss": "accounts",
                    "sub": "usr_01hxy9v1",
                    "iat": 1710000000,
                    "exp": 1710003600,
                    "jti": "b3c9f1e2-1234-5678-9012-abcdef012345",
                    "roles": ["consumer"],
                }
            ]
        }
    }


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    claims: TokenClaims

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIs...",
                    "token_type": "bearer",
                    "expires_in": 3600,
                    "claims": {
                        "iss": "accounts",
                        "sub": "usr_01hxy9v1",
                        "iat": 1710000000,
                        "exp": 1710003600,
                        "jti": "b3c9f1e2-1234-5678-9012-abcdef012345",
                        "roles": ["consumer"],
                    },
                }
            ]
        }
    }
