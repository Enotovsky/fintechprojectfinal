from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.applicant import Applicant
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.enums import ApplicationStatus, UserRole
from app.models.user import User


def seed(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    admin = User(
        email="admin@credit.local",
        full_name="Platform Admin",
        hashed_password=get_password_hash("AdminPass123!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    manager = User(
        email="manager@credit.local",
        full_name="Credit Manager",
        hashed_password=get_password_hash("ManagerPass123!"),
        role=UserRole.CREDIT_MANAGER,
        is_active=True,
    )
    analyst = User(
        email="analyst@credit.local",
        full_name="Risk Analyst",
        hashed_password=get_password_hash("AnalystPass123!"),
        role=UserRole.RISK_ANALYST,
        is_active=True,
    )
    applicant_user = User(
        email="applicant@credit.local",
        full_name="Demo Applicant",
        hashed_password=get_password_hash("ApplicantPass123!"),
        role=UserRole.APPLICANT,
        is_active=True,
    )

    db.add_all([admin, manager, analyst, applicant_user])
    db.commit()
    db.refresh(applicant_user)

    applicant = Applicant(
        user_id=applicant_user.id,
        phone="+10000000000",
        address="123 Demo Street",
        age=32,
        dependents_count=1,
        employment_status="EMPLOYED",
    )
    db.add(applicant)
    db.commit()
    db.refresh(applicant)

    application = Application(
        applicant_id=applicant.id,
        status=ApplicationStatus.SUBMITTED,
        requested_amount=12000,
        requested_term_months=24,
        income=3500,
        other_income=450,
        expenses=1300,
        housing_cost=550,
        monthly_debt_payments=260,
        existing_loans_count=1,
        delinquency_count=0,
        prior_defaults_count=0,
        credit_history_length_months=40,
        average_payment_delay_days=3,
        bureau_score_mock=710,
        job_tenure_months=38,
        banking_relationship_months=56,
        collateral_value=17500,
        has_guarantor=True,
        loan_purpose="AUTO",
        education_level="BACHELOR",
        repeated_application_flag=False,
        passport_series="4510",
        passport_number="123456",
        passport_issued_by="MVD Moscow",
        passport_issued_date=date(2018, 5, 20),
        passport_department_code="770-001",
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    db.add(
        AuditLog(
            actor_user_id=admin.id,
            action="SEED_DATA_CREATED",
            entity_name="Application",
            entity_id=str(application.id),
            details={"note": "Initial demo seed data"},
        )
    )
    db.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db)
    print("Seed data ready")


if __name__ == "__main__":
    main()
