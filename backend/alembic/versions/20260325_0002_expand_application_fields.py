"""expand application fields

Revision ID: 20260325_0002
Revises: 20260313_0001
Create Date: 2026-03-25 00:02:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260325_0002"
down_revision: str | None = "20260313_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "applications",
        sa.Column("other_income", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("housing_cost", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("monthly_debt_payments", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("job_tenure_months", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("banking_relationship_months", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("collateral_value", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "applications",
        sa.Column("has_guarantor", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "applications",
        sa.Column("loan_purpose", sa.String(length=32), nullable=False, server_default="OTHER"),
    )
    op.add_column(
        "applications",
        sa.Column("education_level", sa.String(length=32), nullable=False, server_default="OTHER"),
    )


def downgrade() -> None:
    op.drop_column("applications", "education_level")
    op.drop_column("applications", "loan_purpose")
    op.drop_column("applications", "has_guarantor")
    op.drop_column("applications", "collateral_value")
    op.drop_column("applications", "banking_relationship_months")
    op.drop_column("applications", "job_tenure_months")
    op.drop_column("applications", "monthly_debt_payments")
    op.drop_column("applications", "housing_cost")
    op.drop_column("applications", "other_income")
