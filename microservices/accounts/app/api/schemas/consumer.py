from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from .common import RoleName


class ConsumerRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        description="Plain password input; service must store bcrypt hash, never the raw value.",
    )
    full_name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "alice@example.com",
                    "password": "Passw0rd123",
                    "full_name": "Alice Rivera",
                }
            ]
        }
    }


class ConsumerGoogleAuthRequest(BaseModel):
    id_token: str = Field(description="Google ID token from OAuth sign-in flow.")
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_token": "eyJhbGciOiJSUzI1NiIs...",
                    "email": "alice@example.com",
                    "full_name": "Alice Rivera",
                }
            ]
        }
    }


class ConsumerProfile(BaseModel):
    user_id: str
    email: EmailStr
    role: RoleName = RoleName.consumer
    full_name: Optional[str] = None
    created_at: datetime

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "usr_01hxy9v1",
                    "email": "alice@example.com",
                    "role": "consumer",
                    "full_name": "Alice Rivera",
                    "created_at": "2026-05-30T10:15:30Z",
                }
            ]
        }
    }


class ConsumerAccountResponse(BaseModel):
    user: ConsumerProfile
    is_new: bool = Field(description="True when the account was created in this call.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user": {
                        "user_id": "usr_01hxy9v1",
                        "email": "alice@example.com",
                        "role": "consumer",
                        "full_name": "Alice Rivera",
                        "created_at": "2026-05-30T10:15:30Z",
                    },
                    "is_new": True,
                }
            ]
        }
    }
