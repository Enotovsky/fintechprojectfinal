from datetime import date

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
        other_income=500,
        expenses=1600,
        housing_cost=700,
        monthly_debt_payments=300,
        existing_loans_count=1,
        delinquency_count=0,
        prior_defaults_count=0,
        credit_history_length_months=48,
        average_payment_delay_days=2,
        bureau_score_mock=700,
        job_tenure_months=30,
        banking_relationship_months=48,
        collateral_value=15000,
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

    bundle = build_features(application=application, applicant=applicant)

    assert bundle.features["age"] == 30
    assert bundle.features["income"] == 4000
    assert bundle.features["other_income"] == 500
    assert bundle.features["total_income"] == 4500
    assert bundle.features["expenses"] == 1600
    assert bundle.features["debt_to_income_ratio"] == 1600 / 4500
    assert bundle.features["fixed_obligations_ratio"] == 1000 / 4500
    assert bundle.features["loan_to_income_ratio"] == 10000 / 4500
    assert bundle.features["loan_to_collateral_ratio"] == 10000 / 15000
    assert bundle.features["dependents_count"] == 2
    assert bundle.features["has_guarantor"] == 1
    assert bundle.features["repeated_application_flag"] == 0


def test_build_features_protects_zero_income_division() -> None:
    applicant = Applicant(age=28, dependents_count=0, employment_status="EMPLOYED", user_id=1, phone="1", address="x")
    application = Application(
        applicant_id=1,
        requested_amount=8000,
        requested_term_months=12,
        income=0,
        other_income=0,
        expenses=500,
        housing_cost=100,
        monthly_debt_payments=50,
        existing_loans_count=0,
        delinquency_count=0,
        prior_defaults_count=0,
        credit_history_length_months=12,
        average_payment_delay_days=0,
        bureau_score_mock=650,
        job_tenure_months=0,
        banking_relationship_months=0,
        collateral_value=0,
        has_guarantor=False,
        loan_purpose="OTHER",
        education_level="OTHER",
        repeated_application_flag=False,
        passport_series="4510",
        passport_number="654321",
        passport_issued_by="MVD Moscow",
        passport_issued_date=date(2017, 1, 10),
        passport_department_code="770-001",
    )

    bundle = build_features(application=application, applicant=applicant)

    assert bundle.features["debt_to_income_ratio"] == 500
    assert bundle.features["fixed_obligations_ratio"] == 150
    assert bundle.features["loan_to_income_ratio"] == 8000
    assert bundle.features["loan_to_collateral_ratio"] == 8000
