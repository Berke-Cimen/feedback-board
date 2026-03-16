"""Initial schema

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-03-16 16:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


user_role_enum = sa.Enum("user", "admin", name="userrole")
feedback_status_enum = sa.Enum(
    "open",
    "under_review",
    "planned",
    "in_progress",
    "completed",
    name="feedbackstatus",
)
feedback_category_enum = sa.Enum(
    "feature",
    "bug",
    "improvement",
    "other",
    name="feedbackcategory",
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        user_role_enum.create(bind, checkfirst=True)
        feedback_status_enum.create(bind, checkfirst=True)
        feedback_category_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("full_name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("avatar_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "feedbacks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("category", feedback_category_enum, nullable=False),
        sa.Column("status", feedback_status_enum, nullable=False),
        sa.Column("vote_count", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_feedbacks_created_at"), "feedbacks", ["created_at"], unique=False)
    op.create_index(op.f("ix_feedbacks_status"), "feedbacks", ["status"], unique=False)
    op.create_index(op.f("ix_feedbacks_vote_count"), "feedbacks", ["vote_count"], unique=False)

    op.create_table(
        "votes",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("feedback_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["feedback_id"], ["feedbacks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "feedback_id", name="uq_user_feedback_vote"),
    )
    op.create_index(op.f("ix_votes_created_at"), "votes", ["created_at"], unique=False)
    op.create_index(op.f("ix_votes_feedback_id"), "votes", ["feedback_id"], unique=False)
    op.create_index(op.f("ix_votes_user_id"), "votes", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_votes_user_id"), table_name="votes")
    op.drop_index(op.f("ix_votes_feedback_id"), table_name="votes")
    op.drop_index(op.f("ix_votes_created_at"), table_name="votes")
    op.drop_table("votes")

    op.drop_index(op.f("ix_feedbacks_vote_count"), table_name="feedbacks")
    op.drop_index(op.f("ix_feedbacks_status"), table_name="feedbacks")
    op.drop_index(op.f("ix_feedbacks_created_at"), table_name="feedbacks")
    op.drop_table("feedbacks")

    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        feedback_category_enum.drop(bind, checkfirst=True)
        feedback_status_enum.drop(bind, checkfirst=True)
        user_role_enum.drop(bind, checkfirst=True)
