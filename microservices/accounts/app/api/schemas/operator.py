from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from .common import RoleName


class OperatorCreateRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=12,
        description="Plain password input; service must store bcrypt hash, never the raw value.",
    )
    signup_secret: Optional[str] = Field(
        default=None,
        description="Optional operator signup secret. Required when ACCOUNTS_OPERATOR_SIGNUP_SECRET is set.",
    )
    full_name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "ops@example.com",
                    "password": "Str0ngPassw0rd!",
                    "signup_secret": "operator-invite-123",
                    "full_name": "Ops Manager",
                }
            ]
        }
    }


class OperatorProfile(BaseModel):
    user_id: str
    email: EmailStr
    role: RoleName = RoleName.operator
    full_name: Optional[str] = None
    created_at: datetime

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "usr_02hxy9v1",
                    "email": "ops@example.com",
                    "role": "operator",
                    "full_name": "Ops Manager",
                    "created_at": "2026-05-30T10:20:00Z",
                }
            ]
        }
    }


class OperatorAccountResponse(BaseModel):
    user: OperatorProfile
    is_new: bool = Field(description="True when the account was created in this call.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user": {
                        "user_id": "usr_02hxy9v1",
                        "email": "ops@example.com",
                        "role": "operator",
                        "full_name": "Ops Manager",
                        "created_at": "2026-05-30T10:20:00Z",
                    },
                    "is_new": True,
                }
            ]
        }
    }
