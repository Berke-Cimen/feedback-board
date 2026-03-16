"""Vote database model — association table between User and Feedback."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Vote(Base):
    """Vote model representing a user's upvote on a feedback item.

    The UniqueConstraint on (user_id, feedback_id) ensures that each user
    can only vote once per feedback item, preventing duplicate votes at
    the database level (defense-in-depth).

    Attributes:
        id: Primary key.
        user_id: Foreign key to the voting user.
        feedback_id: Foreign key to the voted feedback.
        created_at: Vote timestamp.
        user: Relationship to the User.
        feedback: Relationship to the Feedback.
    """

    __tablename__ = "votes"
    __table_args__ = (
        UniqueConstraint("user_id", "feedback_id", name="uq_user_feedback_vote"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, index=True
    )
    feedback_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("feedbacks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True
    )

    # Relationships
    user = relationship("User", back_populates="votes", lazy="selectin")
    feedback = relationship("Feedback", back_populates="votes", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Vote(user_id={self.user_id}, feedback_id={self.feedback_id})>"
