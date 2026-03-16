"""Feedback database model."""

import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class FeedbackStatus(str, enum.Enum):
    """Feedback status for Kanban board columns."""

    OPEN = "open"
    UNDER_REVIEW = "under_review"
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class FeedbackCategory(str, enum.Enum):
    """Feedback category enumeration."""

    FEATURE = "feature"
    BUG = "bug"
    IMPROVEMENT = "improvement"
    OTHER = "other"


class Feedback(Base):
    """Product feedback / feature request model.

    Attributes:
        id: Primary key.
        title: Short descriptive title.
        description: Detailed description of the feedback.
        category: Type of feedback (feature, bug, improvement, other).
        status: Current Kanban status.
        vote_count: Denormalized vote count for fast sorting.
        user_id: Foreign key to the author.
        created_at: Submission timestamp.
        updated_at: Last update timestamp.
        author: Relationship to the User who created this feedback.
        votes: Relationship to all votes on this feedback.
    """

    __tablename__ = "feedbacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[FeedbackCategory] = mapped_column(
        Enum(FeedbackCategory), default=FeedbackCategory.FEATURE, nullable=False
    )
    status: Mapped[FeedbackStatus] = mapped_column(
        Enum(FeedbackStatus), default=FeedbackStatus.OPEN, nullable=False, index=True
    )
    vote_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    author = relationship("User", back_populates="feedbacks", lazy="selectin")
    votes = relationship(
        "Vote", back_populates="feedback", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, title='{self.title}', status='{self.status.value}')>"
