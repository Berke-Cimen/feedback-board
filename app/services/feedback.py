"""Feedback business logic service — CRUD, voting, sorting."""

import logging

from sqlalchemy import case, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.feedback import Feedback, FeedbackCategory, FeedbackStatus
from app.models.vote import Vote

logger = logging.getLogger("feedback_board.feedback")


# ── Query Helpers ─────────────────────────────────────────────────────────────


def get_feedbacks(
    db: Session,
    sort: str = "most_voted",
    status: FeedbackStatus | None = None,
    category: FeedbackCategory | None = None,
    search: str | None = None,
    page: int = 1,
    per_page: int = 50,
) -> tuple[list[Feedback], int]:
    """Retrieve feedbacks with sorting, filtering, and pagination.

    Args:
        db: Database session.
        sort: Sorting strategy — 'most_voted', 'recent', 'oldest', 'trending'.
        status: Optional status filter.
        category: Optional category filter.
        search: Optional text search in title/description.
        page: Page number (1-indexed).
        per_page: Items per page.

    Returns:
        Tuple of (feedback list, total count).
    """
    query = db.query(Feedback)

    # Filters
    if status:
        query = query.filter(Feedback.status == status)
    if category:
        query = query.filter(Feedback.category == category)
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            Feedback.title.ilike(search_term) | Feedback.description.ilike(search_term)
        )

    # Total count before pagination
    total = query.count()

    # Sorting
    if sort == "most_voted":
        query = query.order_by(Feedback.vote_count.desc(), Feedback.created_at.desc())
    elif sort == "recent":
        query = query.order_by(Feedback.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Feedback.created_at.asc())
    elif sort == "trending":
        # Trending score: votes per hour with a floor to avoid exploding scores
        # for very fresh feedbacks.
        dialect_name = db.bind.dialect.name if db.bind is not None else ""
        if dialect_name == "sqlite":
            age_hours = (
                (func.julianday(func.current_timestamp()) - func.julianday(Feedback.created_at))
                * 24.0
            )
            safe_age_hours = case((age_hours < 1.0, 1.0), else_=age_hours)
        else:
            age_seconds = func.extract("epoch", func.now() - Feedback.created_at)
            safe_age_hours = case((age_seconds < 3600, 1.0), else_=age_seconds / 3600.0)

        trending_score = Feedback.vote_count / safe_age_hours
        query = query.order_by(trending_score.desc(), Feedback.created_at.desc())
    else:
        query = query.order_by(Feedback.vote_count.desc())

    # Pagination
    offset = (page - 1) * per_page
    feedbacks = query.offset(offset).limit(per_page).all()

    return feedbacks, total


def get_feedback_by_id(db: Session, feedback_id: int) -> Feedback | None:
    """Get a single feedback by ID."""
    return db.query(Feedback).filter(Feedback.id == feedback_id).first()


def create_feedback(
    db: Session,
    title: str,
    description: str,
    category: FeedbackCategory,
    user_id: int,
) -> Feedback:
    """Create a new feedback item."""
    feedback = Feedback(
        title=title,
        description=description,
        category=category,
        user_id=user_id,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback


def update_feedback(
    db: Session,
    feedback: Feedback,
    title: str | None = None,
    description: str | None = None,
    category: FeedbackCategory | None = None,
) -> Feedback:
    """Update an existing feedback item."""
    if title is not None:
        feedback.title = title
    if description is not None:
        feedback.description = description
    if category is not None:
        feedback.category = category
    db.commit()
    db.refresh(feedback)
    return feedback


def update_feedback_status(
    db: Session, feedback: Feedback, status: FeedbackStatus
) -> Feedback:
    """Update a feedback item's Kanban status (admin only)."""
    feedback.status = status
    db.commit()
    db.refresh(feedback)
    return feedback


def delete_feedback(db: Session, feedback: Feedback) -> None:
    """Permanently delete a feedback item and its votes (cascade)."""
    db.delete(feedback)
    db.commit()


# ── Voting ────────────────────────────────────────────────────────────────────


def toggle_vote(db: Session, user_id: int, feedback_id: int) -> tuple[bool, int]:
    """Toggle a user's vote on a feedback item.

    If the user has already voted, the vote is removed.
    If the user hasn't voted, a new vote is added.
    The denormalized vote_count is updated atomically.

    Args:
        db: Database session.
        user_id: The voting user's ID.
        feedback_id: The feedback item's ID.

    Returns:
        Tuple of (voted: bool, new_vote_count: int).
    """
    existing_vote = (
        db.query(Vote)
        .filter(Vote.user_id == user_id, Vote.feedback_id == feedback_id)
        .first()
    )

    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not feedback:
        raise ValueError("Feedback not found")

    if existing_vote:
        # Remove vote
        db.delete(existing_vote)
        db.commit()
        _sync_feedback_vote_count(db, feedback)
        return False, feedback.vote_count
    else:
        # Add vote
        vote = Vote(user_id=user_id, feedback_id=feedback_id)
        db.add(vote)
        try:
            db.commit()
        except IntegrityError:
            # Concurrent duplicate vote insert: keep operation idempotent.
            db.rollback()
            logger.warning(
                "Concurrent vote insert detected for feedback_id=%s user_id=%s",
                feedback_id,
                user_id,
            )

        _sync_feedback_vote_count(db, feedback)
        return True, feedback.vote_count


def _sync_feedback_vote_count(db: Session, feedback: Feedback) -> None:
    """Keep denormalized feedback.vote_count consistent with votes table."""
    vote_count = db.query(func.count(Vote.id)).filter(Vote.feedback_id == feedback.id).scalar()
    feedback.vote_count = int(vote_count or 0)
    db.commit()
    db.refresh(feedback)


def has_user_voted(db: Session, user_id: int, feedback_id: int) -> bool:
    """Check if a user has already voted on a feedback item."""
    return (
        db.query(Vote)
        .filter(Vote.user_id == user_id, Vote.feedback_id == feedback_id)
        .first()
        is not None
    )


def get_voters(db: Session, feedback_id: int) -> list[Vote]:
    """Get all votes for a feedback item with user info."""
    return (
        db.query(Vote)
        .filter(Vote.feedback_id == feedback_id)
        .order_by(Vote.created_at.desc())
        .all()
    )
