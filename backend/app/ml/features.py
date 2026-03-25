from __future__ import annotations

from dataclasses import dataclass

from app.models.applicant import Applicant
from app.models.application import Application

LOAN_PURPOSE_SCORE: dict[str, float] = {
    "PERSONAL": 0.40,
    "AUTO": 0.30,
    "MORTGAGE": 0.20,
    "EDUCATION": 0.25,
    "BUSINESS": 0.55,
    "MEDICAL": 0.50,
    "OTHER": 0.45,
}

EDUCATION_LEVEL_SCORE: dict[str, float] = {
    "NONE": 0.95,
    "SECONDARY": 0.75,
    "VOCATIONAL": 0.60,
    "BACHELOR": 0.40,
    "MASTER": 0.30,
    "DOCTORATE": 0.20,
    "OTHER": 0.50,
}

FEATURE_COLUMNS: list[str] = [
    "age",
    "income",
    "other_income",
    "total_income",
    "expenses",
    "housing_cost",
    "monthly_debt_payments",
    "debt_to_income_ratio",
    "fixed_obligations_ratio",
    "requested_amount",
    "requested_term_months",
    "loan_to_income_ratio",
    "loan_to_collateral_ratio",
    "existing_loans_count",
    "delinquency_count",
    "prior_defaults_count",
    "credit_history_length_months",
    "average_payment_delay_days",
    "bureau_score_mock",
    "job_tenure_months",
    "banking_relationship_months",
    "dependents_count",
    "has_guarantor",
    "repeated_application_flag",
    "loan_purpose_score",
    "education_level_score",
]


@dataclass(frozen=True)
class FeatureBundle:
    features: dict[str, float]


def _to_float(value: float | int | None, default: float = 0.0) -> float:
    if value is None:
        return default
    return float(value)


def build_features(application: Application, applicant: Applicant) -> FeatureBundle:
    # Defensive denominator protection to avoid ZeroDivisionError and unstable ratios.
    income = _to_float(application.income)
    other_income = _to_float(application.other_income)
    total_income = income + other_income

    expenses = _to_float(application.expenses)
    housing_cost = _to_float(application.housing_cost)
    monthly_debt_payments = _to_float(application.monthly_debt_payments)

    dti = expenses / max(total_income, 1.0)
    fixed_obligations_ratio = (housing_cost + monthly_debt_payments) / max(total_income, 1.0)
    loan_to_income_ratio = _to_float(application.requested_amount) / max(total_income, 1.0)
    loan_to_collateral_ratio = _to_float(application.requested_amount) / max(
        _to_float(application.collateral_value),
        1.0,
    )

    loan_purpose = str(application.loan_purpose).upper()
    education_level = str(application.education_level).upper()

    features = {
        "age": _to_float(applicant.age),
        "income": income,
        "other_income": other_income,
        "total_income": total_income,
        "expenses": expenses,
        "housing_cost": housing_cost,
        "monthly_debt_payments": monthly_debt_payments,
        "debt_to_income_ratio": float(dti),
        "fixed_obligations_ratio": float(fixed_obligations_ratio),
        "requested_amount": _to_float(application.requested_amount),
        "requested_term_months": _to_float(application.requested_term_months),
        "loan_to_income_ratio": float(loan_to_income_ratio),
        "loan_to_collateral_ratio": float(loan_to_collateral_ratio),
        "existing_loans_count": _to_float(application.existing_loans_count),
        "delinquency_count": _to_float(application.delinquency_count),
        "prior_defaults_count": _to_float(application.prior_defaults_count),
        "credit_history_length_months": _to_float(application.credit_history_length_months),
        "average_payment_delay_days": _to_float(application.average_payment_delay_days),
        "bureau_score_mock": _to_float(application.bureau_score_mock),
        "job_tenure_months": _to_float(application.job_tenure_months),
        "banking_relationship_months": _to_float(application.banking_relationship_months),
        "dependents_count": _to_float(applicant.dependents_count),
        "has_guarantor": float(1 if bool(application.has_guarantor) else 0),
        "repeated_application_flag": float(1 if bool(application.repeated_application_flag) else 0),
        "loan_purpose_score": float(LOAN_PURPOSE_SCORE.get(loan_purpose, LOAN_PURPOSE_SCORE["OTHER"])),
        "education_level_score": float(
            EDUCATION_LEVEL_SCORE.get(education_level, EDUCATION_LEVEL_SCORE["OTHER"])
        ),
    }
    return FeatureBundle(features=features)
