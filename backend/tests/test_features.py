from app.ml.features import build_features
from app.models.applicant import Applicant
from app.models.application import Application


def test_build_features_contains_expected_columns() -> None:
    applicant = Applicant(age=30, dependents_count=2, employment_status="EMPLOYED", user_id=1, phone="1", address="x")
    application = Application(
        applicant_id=1,
        requested_amount=10000,
        requested_term_months=24,
        income=4000,
        expenses=1600,
        existing_loans_count=1,
        delinquency_count=0,
        prior_defaults_count=0,
        credit_history_length_months=48,
        average_payment_delay_days=2,
        bureau_score_mock=700,
        repeated_application_flag=False,
    )

    bundle = build_features(application=application, applicant=applicant)

    assert bundle.features["age"] == 30
    assert bundle.features["income"] == 4000
    assert bundle.features["expenses"] == 1600
    assert bundle.features["debt_to_income_ratio"] == 0.4
    assert bundle.features["dependents_count"] == 2
    assert bundle.features["repeated_application_flag"] == 0


def test_build_features_protects_zero_income_division() -> None:
    applicant = Applicant(age=28, dependents_count=0, employment_status="EMPLOYED", user_id=1, phone="1", address="x")
    application = Application(
        applicant_id=1,
        requested_amount=8000,
        requested_term_months=12,
        income=0,
        expenses=500,
        existing_loans_count=0,
        delinquency_count=0,
        prior_defaults_count=0,
        credit_history_length_months=12,
        average_payment_delay_days=0,
        bureau_score_mock=650,
        repeated_application_flag=False,
    )

    bundle = build_features(application=application, applicant=applicant)

    assert bundle.features["debt_to_income_ratio"] == 500
