from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.enums import ApplicationStatus

if TYPE_CHECKING:
    from app.models.applicant import Applicant
    from app.models.credit_history_snapshot import CreditHistorySnapshot
    from app.models.decision import Decision
    from app.models.document import Document
    from app.models.feature_snapshot import FeatureSnapshot
    from app.models.score_result import ScoreResult


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)
    applicant_id: Mapped[int] = mapped_column(ForeignKey("applicants.id", ondelete="CASCADE"), index=True)
    status: Mapped[ApplicationStatus] = mapped_column(
        Enum(ApplicationStatus, name="application_status"),
        default=ApplicationStatus.DRAFT,
        nullable=False,
    )

    requested_amount: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    requested_term_months: Mapped[int] = mapped_column(Integer, nullable=False)
    income: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    other_income: Mapped[float] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    expenses: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    housing_cost: Mapped[float] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    monthly_debt_payments: Mapped[float] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    existing_loans_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    delinquency_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    prior_defaults_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    credit_history_length_months: Mapped[int] = mapped_column(Integer, nullable=False)
    average_payment_delay_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bureau_score_mock: Mapped[int] = mapped_column(Integer, nullable=False)
    job_tenure_months: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    banking_relationship_months: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    collateral_value: Mapped[float] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    has_guarantor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    loan_purpose: Mapped[str] = mapped_column(String(32), default="OTHER", nullable=False)
    education_level: Mapped[str] = mapped_column(String(32), default="OTHER", nullable=False)
    repeated_application_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    passport_series: Mapped[str] = mapped_column(String(16), nullable=False)
    passport_number: Mapped[str] = mapped_column(String(16), nullable=False)
    passport_issued_by: Mapped[str] = mapped_column(String(255), nullable=False)
    passport_issued_date: Mapped[date] = mapped_column(Date, nullable=False)
    passport_department_code: Mapped[str] = mapped_column(String(16), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    applicant: Mapped[Applicant] = relationship(back_populates="applications")
    documents: Mapped[list[Document]] = relationship(back_populates="application")
    credit_history_snapshots: Mapped[list[CreditHistorySnapshot]] = relationship(
        back_populates="application"
    )
    feature_snapshots: Mapped[list[FeatureSnapshot]] = relationship(back_populates="application")
    score_results: Mapped[list[ScoreResult]] = relationship(back_populates="application")
    decisions: Mapped[list[Decision]] = relationship(back_populates="application")
