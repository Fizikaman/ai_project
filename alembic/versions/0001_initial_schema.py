"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-04-13 19:30:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

# revision identifiers, used by Alembic.
revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if not inspector.has_table("tasks"):
        op.create_table(
            "tasks",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("external_id", sa.String(length=32), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("status", sa.String(length=32), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
    task_indexes = {idx["name"] for idx in inspector.get_indexes("tasks")} if inspector.has_table("tasks") else set()
    if "ix_tasks_external_id" not in task_indexes:
        op.create_index("ix_tasks_external_id", "tasks", ["external_id"], unique=True)

    if not inspector.has_table("user_states"):
        op.create_table(
            "user_states",
            sa.Column("user_id", sa.String(length=255), nullable=False),
            sa.Column("messages_json", sa.Text(), nullable=False),
            sa.Column("task_id", sa.String(length=255), nullable=True),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.PrimaryKeyConstraint("user_id"),
        )

    if not inspector.has_table("task_comments"):
        op.create_table(
            "task_comments",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("task_id", sa.Integer(), nullable=False),
            sa.Column("comment", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.ForeignKeyConstraint(["task_id"], ["tasks.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
    comment_indexes = {idx["name"] for idx in inspector.get_indexes("task_comments")} if inspector.has_table("task_comments") else set()
    if "ix_task_comments_task_id" not in comment_indexes:
        op.create_index("ix_task_comments_task_id", "task_comments", ["task_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_task_comments_task_id", table_name="task_comments")
    op.drop_table("task_comments")
    op.drop_table("user_states")
    op.drop_index("ix_tasks_external_id", table_name="tasks")
    op.drop_table("tasks")
