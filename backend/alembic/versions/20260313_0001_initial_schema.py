"""initial schema

Revision ID: 20260313_0001
Revises:
Create Date: 2026-03-13 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260313_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


user_role_enum = postgresql.ENUM(
    "APPLICANT",
    "CREDIT_MANAGER",
    "RISK_ANALYST",
    "ADMIN",
    name="user_role",
    create_type=False,
)
application_status_enum = postgresql.ENUM(
    "DRAFT",
    "SUBMITTED",
    "UNDER_REVIEW",
    "DECIDED",
    name="application_status",
    create_type=False,
)
document_type_enum = postgresql.ENUM(
    "PASSPORT",
    "BANK_STATEMENT",
    "INCOME_PROOF",
    "OTHER",
    name="document_type",
    create_type=False,
)
risk_band_enum = postgresql.ENUM("LOW", "MEDIUM", "HIGH", name="risk_band", create_type=False)
decision_type_enum = postgresql.ENUM(
    "APPROVE",
    "REJECT",
    "MANUAL_REVIEW",
    name="decision_type",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    user_role_enum.create(bind, checkfirst=True)
    application_status_enum.create(bind, checkfirst=True)
    document_type_enum.create(bind, checkfirst=True)
    risk_band_enum.create(bind, checkfirst=True)
    decision_type_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)

    op.create_table(
        "applicants",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("dependents_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("employment_status", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("applicant_id", sa.Integer(), nullable=False),
        sa.Column("status", application_status_enum, nullable=False, server_default="DRAFT"),
        sa.Column("requested_amount", sa.Numeric(14, 2), nullable=False),
        sa.Column("requested_term_months", sa.Integer(), nullable=False),
        sa.Column("income", sa.Numeric(14, 2), nullable=False),
        sa.Column("expenses", sa.Numeric(14, 2), nullable=False),
        sa.Column("existing_loans_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("delinquency_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("prior_defaults_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("credit_history_length_months", sa.Integer(), nullable=False),
        sa.Column("average_payment_delay_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("bureau_score_mock", sa.Integer(), nullable=False),
        sa.Column("repeated_application_flag", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["applicant_id"], ["applicants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_applications_applicant_id"), "applications", ["applicant_id"], unique=False)

    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("document_type", document_type_enum, nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stored_filename"),
    )
    op.create_index(op.f("ix_documents_application_id"), "documents", ["application_id"], unique=False)

    op.create_table(
        "credit_history_snapshots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("applicant_id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("delinquency_count", sa.Integer(), nullable=False),
        sa.Column("prior_defaults_count", sa.Integer(), nullable=False),
        sa.Column("credit_history_length_months", sa.Integer(), nullable=False),
        sa.Column("average_payment_delay_days", sa.Integer(), nullable=False),
        sa.Column("bureau_score_mock", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["applicant_id"], ["applicants.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_credit_history_snapshots_applicant_id"),
        "credit_history_snapshots",
        ["applicant_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_credit_history_snapshots_application_id"),
        "credit_history_snapshots",
        ["application_id"],
        unique=False,
    )

    op.create_table(
        "feature_snapshots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("features", sa.JSON(), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_feature_snapshots_application_id"),
        "feature_snapshots",
        ["application_id"],
        unique=False,
    )

    op.create_table(
        "score_results",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("pd", sa.Numeric(8, 6), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("risk_band", risk_band_enum, nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_score_results_application_id"), "score_results", ["application_id"], unique=False)

    op.create_table(
        "decisions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("decision", decision_type_enum, nullable=False),
        sa.Column("reason_codes", sa.JSON(), nullable=False),
        sa.Column("reason_details", sa.Text(), nullable=True),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("decided_by_user_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["decided_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_decisions_application_id"), "decisions", ["application_id"], unique=False)

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("actor_user_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(length=128), nullable=False),
        sa.Column("entity_name", sa.String(length=64), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_audit_logs_action"), "audit_logs", ["action"], unique=False)
    op.create_index(op.f("ix_audit_logs_actor_user_id"), "audit_logs", ["actor_user_id"], unique=False)
    op.create_index(op.f("ix_audit_logs_entity_id"), "audit_logs", ["entity_id"], unique=False)
    op.create_index(op.f("ix_audit_logs_entity_name"), "audit_logs", ["entity_name"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_audit_logs_entity_name"), table_name="audit_logs")
    op.drop_index(op.f("ix_audit_logs_entity_id"), table_name="audit_logs")
    op.drop_index(op.f("ix_audit_logs_actor_user_id"), table_name="audit_logs")
    op.drop_index(op.f("ix_audit_logs_action"), table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index(op.f("ix_decisions_application_id"), table_name="decisions")
    op.drop_table("decisions")

    op.drop_index(op.f("ix_score_results_application_id"), table_name="score_results")
    op.drop_table("score_results")

    op.drop_index(op.f("ix_feature_snapshots_application_id"), table_name="feature_snapshots")
    op.drop_table("feature_snapshots")

    op.drop_index(op.f("ix_credit_history_snapshots_application_id"), table_name="credit_history_snapshots")
    op.drop_index(op.f("ix_credit_history_snapshots_applicant_id"), table_name="credit_history_snapshots")
    op.drop_table("credit_history_snapshots")

    op.drop_index(op.f("ix_documents_application_id"), table_name="documents")
    op.drop_table("documents")

    op.drop_index(op.f("ix_applications_applicant_id"), table_name="applications")
    op.drop_table("applications")

    op.drop_table("applicants")

    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_table("users")

    bind = op.get_bind()
    decision_type_enum.drop(bind, checkfirst=True)
    risk_band_enum.drop(bind, checkfirst=True)
    document_type_enum.drop(bind, checkfirst=True)
    application_status_enum.drop(bind, checkfirst=True)
    user_role_enum.drop(bind, checkfirst=True)
