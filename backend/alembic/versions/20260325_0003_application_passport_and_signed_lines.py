"""add application passport fields and signed document line metadata

Revision ID: 20260325_0003
Revises: 20260325_0002
Create Date: 2026-03-25 00:30:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260325_0003"
down_revision: str | None = "20260325_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "applications",
        sa.Column("passport_series", sa.String(length=16), nullable=False, server_default="UNKNOWN"),
    )
    op.add_column(
        "applications",
        sa.Column("passport_number", sa.String(length=16), nullable=False, server_default="UNKNOWN"),
    )
    op.add_column(
        "applications",
        sa.Column("passport_issued_by", sa.String(length=255), nullable=False, server_default="UNKNOWN"),
    )
    op.add_column(
        "applications",
        sa.Column("passport_issued_date", sa.Date(), nullable=False, server_default="1970-01-01"),
    )
    op.add_column(
        "applications",
        sa.Column(
            "passport_department_code",
            sa.String(length=16),
            nullable=False,
            server_default="UNKNOWN",
        ),
    )

    op.add_column(
        "documents",
        sa.Column(
            "application_line_key",
            sa.String(length=64),
            nullable=False,
            server_default="requested_amount",
        ),
    )
    op.add_column(
        "documents",
        sa.Column("is_signed", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )


def downgrade() -> None:
    op.drop_column("documents", "is_signed")
    op.drop_column("documents", "application_line_key")

    op.drop_column("applications", "passport_department_code")
    op.drop_column("applications", "passport_issued_date")
    op.drop_column("applications", "passport_issued_by")
    op.drop_column("applications", "passport_number")
    op.drop_column("applications", "passport_series")
