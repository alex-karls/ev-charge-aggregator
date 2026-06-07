from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str | None = None


class OperatorSignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12)
    signup_secret: str | None = None
    full_name: str | None = None


class GoogleAuthRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_token: str = Field(min_length=1)
