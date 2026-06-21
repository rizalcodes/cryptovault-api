import re
from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_-]+$")

# Minimum password requirements:
#   - At least 8 characters
#   - At least one uppercase letter
#   - At least one lowercase letter
#   - At least one digit
#   - At least one special character
_PASSWORD_SPECIAL = re.compile(r"[!@#$%^&*(),.?\":{}|<>]")


# ---------------------------------------------------------------------------
# UserCreate
# ---------------------------------------------------------------------------

class UserCreate(BaseModel):
    email: Annotated[
        EmailStr,
        Field(
            examples=["alice@example.com"],
            description="Valid email address. Used for login and notifications.",
        ),
    ]
    username: Annotated[
        str,
        Field(
            min_length=3,
            max_length=32,
            examples=["alice_42"],
            description="3–32 characters. Letters, digits, underscores, and hyphens only.",
        ),
    ]
    password: Annotated[
        str,
        Field(
            min_length=8,
            max_length=128,
            examples=["S3cur3P@ss!"],
            description=(
                "8–128 characters. Must contain at least one uppercase letter, "
                "one lowercase letter, one digit, and one special character."
            ),
        ),
    ]

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not _USERNAME_RE.match(v):
            raise ValueError(
                "Username may only contain letters, digits, underscores, and hyphens."
            )
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        errors: list[str] = []
        if not any(c.isupper() for c in v):
            errors.append("at least one uppercase letter")
        if not any(c.islower() for c in v):
            errors.append("at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            errors.append("at least one digit")
        if not _PASSWORD_SPECIAL.search(v):
            errors.append("at least one special character (!@#$%^&*(),.?\":{}|<>)")
        if errors:
            raise ValueError("Password must contain: " + ", ".join(errors) + ".")
        return v

    model_config = ConfigDict(str_strip_whitespace=True)


# ---------------------------------------------------------------------------
# UserLogin
# ---------------------------------------------------------------------------

class UserLogin(BaseModel):
    email: Annotated[
        EmailStr,
        Field(
            examples=["alice@example.com"],
            description="Registered email address.",
        ),
    ]
    password: Annotated[
        str,
        Field(
            min_length=1,
            max_length=128,
            examples=["S3cur3P@ss!"],
            description="Account password.",
        ),
    ]

    model_config = ConfigDict(str_strip_whitespace=True)


# ---------------------------------------------------------------------------
# UserResponse
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    id: int
    
    email: Annotated[
        EmailStr,
        Field(description="User's email address."),
    ]
    username: Annotated[
        str,
        Field(description="User's display name."),
    ]
    is_active: Annotated[
        bool,
        Field(description="Whether the account is active."),
    ]
    created_at: Annotated[
        datetime,
        Field(description="UTC timestamp of account creation."),
    ]

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


# ---------------------------------------------------------------------------
# TokenResponse
# ---------------------------------------------------------------------------

class TokenResponse(BaseModel):
    access_token: Annotated[
        str,
        Field(description="Short-lived JWT access token (expires in 30 minutes)."),
    ]
    refresh_token: Annotated[
        str,
        Field(description="Long-lived JWT refresh token (expires in 7 days)."),
    ]
    token_type: Annotated[
        str,
        Field(default="bearer", description="OAuth2 token type. Always 'bearer'."),
    ] = "bearer"
