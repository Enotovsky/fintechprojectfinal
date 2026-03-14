from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.applicant import Applicant
    from app.models.application import Application


class CreditHistorySnapshot(Base):
    __tablename__ = "credit_history_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    applicant_id: Mapped[int] = mapped_column(
        ForeignKey("applicants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    delinquency_count: Mapped[int] = mapped_column(Integer, nullable=False)
    prior_defaults_count: Mapped[int] = mapped_column(Integer, nullable=False)
    credit_history_length_months: Mapped[int] = mapped_column(Integer, nullable=False)
    average_payment_delay_days: Mapped[int] = mapped_column(Integer, nullable=False)
    bureau_score_mock: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    applicant: Mapped[Applicant] = relationship(back_populates="credit_history_snapshots")
    application: Mapped[Application] = relationship(back_populates="credit_history_snapshots")
