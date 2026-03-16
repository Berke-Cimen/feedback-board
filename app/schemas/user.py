"""Pydantic schemas for User endpoints."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.user import UserRole


# ── Request Schemas ──────────────────────────────────────────────────────────


class UserRegister(BaseModel):
    """Schema for user registration."""

    full_name: str = Field(..., min_length=2, max_length=100, examples=["Ahmet Yılmaz"])
    email: EmailStr = Field(..., examples=["ahmet@example.com"])
    password: str = Field(..., min_length=6, max_length=128, examples=["güçlü_şifre123"])

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return normalized

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr = Field(..., examples=["ahmet@example.com"])
    password: str = Field(..., examples=["güçlü_şifre123"])

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


# ── Response Schemas ─────────────────────────────────────────────────────────


class UserResponse(BaseModel):
    """Public user information returned in responses."""

    id: int
    full_name: str
    email: str
    role: UserRole
    avatar_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class UserBrief(BaseModel):
    """Minimal user info embedded in other responses."""

    id: int
    full_name: str
    avatar_url: str | None = None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """JWT token response after login/register."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
