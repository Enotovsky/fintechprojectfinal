from __future__ import annotations

from dataclasses import dataclass

from app.models.applicant import Applicant
from app.models.application import Application

FEATURE_COLUMNS: list[str] = [
    "age",
    "income",
    "expenses",
    "debt_to_income_ratio",
    "requested_amount",
    "requested_term_months",
    "existing_loans_count",
    "delinquency_count",
    "prior_defaults_count",
    "credit_history_length_months",
    "average_payment_delay_days",
    "bureau_score_mock",
    "dependents_count",
    "repeated_application_flag",
]


@dataclass(frozen=True)
class FeatureBundle:
    features: dict[str, float]


def build_features(application: Application, applicant: Applicant) -> FeatureBundle:
    # Defensive denominator protection to avoid ZeroDivisionError and unstable DTI.
    income = float(application.income)
    expenses = float(application.expenses)
    dti = expenses / max(income, 1.0)

    features = {
        "age": float(applicant.age),
        "income": income,
        "expenses": expenses,
        "debt_to_income_ratio": float(dti),
        "requested_amount": float(application.requested_amount),
        "requested_term_months": float(application.requested_term_months),
        "existing_loans_count": float(application.existing_loans_count),
        "delinquency_count": float(application.delinquency_count),
        "prior_defaults_count": float(application.prior_defaults_count),
        "credit_history_length_months": float(application.credit_history_length_months),
        "average_payment_delay_days": float(application.average_payment_delay_days),
        "bureau_score_mock": float(application.bureau_score_mock),
        "dependents_count": float(applicant.dependents_count),
        "repeated_application_flag": float(1 if application.repeated_application_flag else 0),
    }
    return FeatureBundle(features=features)
