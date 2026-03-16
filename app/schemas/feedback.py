"""Pydantic schemas for Feedback endpoints."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.feedback import FeedbackCategory, FeedbackStatus
from app.schemas.user import UserBrief


# ── Request Schemas ──────────────────────────────────────────────────────────


class FeedbackCreate(BaseModel):
    """Schema for creating a new feedback item."""

    title: str = Field(
        ..., min_length=5, max_length=200, examples=["Karanlık mod desteği eklensin"]
    )
    description: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        examples=["Göz yorgunluğunu azaltmak için karanlık tema seçeneği olmalı."],
    )
    category: FeedbackCategory = Field(
        default=FeedbackCategory.FEATURE, examples=["feature"]
    )


class FeedbackUpdate(BaseModel):
    """Schema for updating an existing feedback item."""

    title: str | None = Field(None, min_length=5, max_length=200)
    description: str | None = Field(None, min_length=10, max_length=5000)
    category: FeedbackCategory | None = None


class FeedbackStatusUpdate(BaseModel):
    """Schema for updating feedback status (admin only)."""

    status: FeedbackStatus = Field(..., examples=["planned"])


# ── Response Schemas ─────────────────────────────────────────────────────────


class FeedbackResponse(BaseModel):
    """Full feedback response with author info."""

    id: int
    title: str
    description: str
    category: FeedbackCategory
    status: FeedbackStatus
    vote_count: int
    author: UserBrief
    has_voted: bool = False  # Whether the current user has voted
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class FeedbackListResponse(BaseModel):
    """Paginated feedback list response."""

    items: list[FeedbackResponse]
    total: int
    page: int
    per_page: int
