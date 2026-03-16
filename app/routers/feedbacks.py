"""Feedback router — CRUD, voting, and status management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db, get_optional_user, require_admin
from app.models.feedback import FeedbackCategory, FeedbackStatus
from app.models.user import User, UserRole
from app.rate_limit import limiter
from app.schemas.feedback import (
    FeedbackCreate,
    FeedbackListResponse,
    FeedbackResponse,
    FeedbackStatusUpdate,
    FeedbackUpdate,
)
from app.schemas.vote import VoteDetail, VoteListResponse, VoteResponse
from app.services import feedback as feedback_service

router = APIRouter(prefix="/api/v1/feedbacks", tags=["Feedbacks"])


# ── Helpers ───────────────────────────────────────────────────────────────────


def _enrich_feedback(feedback, current_user: User | None) -> FeedbackResponse:
    """Convert a Feedback model to a response with has_voted flag."""
    has_voted = False
    if current_user:
        has_voted = any(v.user_id == current_user.id for v in feedback.votes)

    return FeedbackResponse(
        id=feedback.id,
        title=feedback.title,
        description=feedback.description,
        category=feedback.category,
        status=feedback.status,
        vote_count=feedback.vote_count,
        author={
            "id": feedback.author.id,
            "full_name": feedback.author.full_name,
            "avatar_url": feedback.author.avatar_url,
        },
        has_voted=has_voted,
        created_at=feedback.created_at,
        updated_at=feedback.updated_at,
    )


# ── List / Search ────────────────────────────────────────────────────────────


@router.get(
    "",
    response_model=FeedbackListResponse,
    summary="List all feedbacks",
)
def list_feedbacks(
    sort: str = Query("most_voted", pattern="^(most_voted|recent|oldest|trending)$"),
    status: FeedbackStatus | None = Query(None),
    category: FeedbackCategory | None = Query(None),
    search: str | None = Query(None, max_length=200),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Retrieve feedbacks with sorting, filtering, and pagination.

    - **sort**: `most_voted` | `recent` | `oldest` | `trending`
    - **status**: Filter by Kanban status.
    - **category**: Filter by category.
    - **search**: Full-text search in title and description.
    - **page**: Page number (starts at 1).
    - **per_page**: Items per page (max 100).
    """
    feedbacks, total = feedback_service.get_feedbacks(
        db,
        sort=sort,
        status=status,
        category=category,
        search=search,
        page=page,
        per_page=per_page,
    )

    items = [_enrich_feedback(f, current_user) for f in feedbacks]
    return FeedbackListResponse(
        items=items, total=total, page=page, per_page=per_page
    )


# ── Create ────────────────────────────────────────────────────────────────────


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new feedback",
)
@limiter.limit("20/minute")
def create_feedback(
    request: Request,
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit a new product feedback or feature request.

    Requires authentication.
    """
    feedback = feedback_service.create_feedback(
        db,
        title=payload.title,
        description=payload.description,
        category=payload.category,
        user_id=current_user.id,
    )
    return _enrich_feedback(feedback, current_user)


# ── Read ──────────────────────────────────────────────────────────────────────


@router.get(
    "/{feedback_id}",
    response_model=FeedbackResponse,
    summary="Get a single feedback",
)
def get_feedback(
    feedback_id: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Retrieve a specific feedback item by ID."""
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )
    return _enrich_feedback(feedback, current_user)


# ── Update ────────────────────────────────────────────────────────────────────


@router.put(
    "/{feedback_id}",
    response_model=FeedbackResponse,
    summary="Update a feedback",
)
@limiter.limit("30/minute")
def update_feedback(
    request: Request,
    feedback_id: int,
    payload: FeedbackUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a feedback item. Only the original author can update.

    Admins can also update any feedback.
    """
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )

    if feedback.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own feedback.",
        )

    updated = feedback_service.update_feedback(
        db,
        feedback,
        title=payload.title,
        description=payload.description,
        category=payload.category,
    )
    return _enrich_feedback(updated, current_user)


# ── Delete ────────────────────────────────────────────────────────────────────


@router.delete(
    "/{feedback_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a feedback",
)
@limiter.limit("20/minute")
def delete_feedback(
    request: Request,
    feedback_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a feedback item. Only the author or an admin can delete."""
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )

    if feedback.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own feedback.",
        )

    feedback_service.delete_feedback(db, feedback)


# ── Status Update (Admin) ────────────────────────────────────────────────────


@router.put(
    "/{feedback_id}/status",
    response_model=FeedbackResponse,
    summary="Update feedback status (admin only)",
)
@limiter.limit("30/minute")
def update_status(
    request: Request,
    feedback_id: int,
    payload: FeedbackStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Change a feedback item's Kanban board status.

    **Admin only.** Valid statuses: `open`, `under_review`, `planned`,
    `in_progress`, `completed`.
    """
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )

    updated = feedback_service.update_feedback_status(db, feedback, payload.status)
    return _enrich_feedback(updated, admin)


# ── Vote Toggle ───────────────────────────────────────────────────────────────


@router.post(
    "/{feedback_id}/vote",
    response_model=VoteResponse,
    summary="Toggle vote on a feedback",
)
@limiter.limit("60/minute")
def toggle_vote(
    request: Request,
    feedback_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Toggle the current user's vote on a feedback item.

    - If the user hasn't voted yet → adds a vote.
    - If the user has already voted → removes the vote.

    This prevents duplicate voting by design (toggle pattern + DB constraint).
    """
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )

    voted, vote_count = feedback_service.toggle_vote(db, current_user.id, feedback_id)
    return VoteResponse(voted=voted, vote_count=vote_count)


# ── Voter List ────────────────────────────────────────────────────────────────


@router.get(
    "/{feedback_id}/votes",
    response_model=VoteListResponse,
    summary="List voters on a feedback",
)
def list_voters(
    feedback_id: int,
    db: Session = Depends(get_db),
):
    """Get the list of users who voted on a specific feedback item."""
    feedback = feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found.",
        )

    votes = feedback_service.get_voters(db, feedback_id)
    voters = [
        VoteDetail(
            user={
                "id": v.user.id,
                "full_name": v.user.full_name,
                "avatar_url": v.user.avatar_url,
            },
            created_at=v.created_at,
        )
        for v in votes
    ]
    return VoteListResponse(voters=voters, total=len(voters))
