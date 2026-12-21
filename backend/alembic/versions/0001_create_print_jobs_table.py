"""Create print_jobs table (non-PII metadata only).

Revision ID: 0001_create_print_jobs
Revises:
Create Date: 2026-12-21
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_create_print_jobs"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "print_jobs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("job_type", sa.String(length=32), nullable=False),
        sa.Column("print_mode", sa.String(length=16), nullable=False),
        sa.Column("card_count", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("operator_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("print_jobs")
