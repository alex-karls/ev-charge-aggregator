from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from .common import RoleName


class ProviderSignupRequest(BaseModel):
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
                    "email": "provider@example.com",
                    "password": "Passw0rd123",
                    "full_name": "Provider Admin",
                }
            ]
        }
    }


class ProviderProfile(BaseModel):
    user_id: str
    email: EmailStr
    role: RoleName = RoleName.provider
    full_name: Optional[str] = None
    created_at: datetime

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "usr_03hxy9v1",
                    "email": "provider@example.com",
                    "role": "provider",
                    "full_name": "Provider Admin",
                    "created_at": "2026-05-30T10:30:00Z",
                }
            ]
        }
    }


class ProviderAccountResponse(BaseModel):
    user: ProviderProfile
    is_new: bool = Field(description="True when the account was created in this call.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user": {
                        "user_id": "usr_03hxy9v1",
                        "email": "provider@example.com",
                        "role": "provider",
                        "full_name": "Provider Admin",
                        "created_at": "2026-05-30T10:30:00Z",
                    },
                    "is_new": True,
                }
            ]
        }
    }
