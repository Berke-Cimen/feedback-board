"""Pydantic schemas for Vote endpoints."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.user import UserBrief


class VoteResponse(BaseModel):
    """Vote toggle response."""

    voted: bool  # True if vote was added, False if removed
    vote_count: int  # Updated total vote count

    model_config = {"from_attributes": True}


class VoteDetail(BaseModel):
    """Detailed vote info with user data."""

    user: UserBrief
    created_at: datetime

    model_config = {"from_attributes": True}


class VoteListResponse(BaseModel):
    """List of voters on a feedback item."""

    voters: list[VoteDetail]
    total: int
