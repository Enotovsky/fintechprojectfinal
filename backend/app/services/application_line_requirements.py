from __future__ import annotations

APPLICATION_REQUIRED_LINE_KEYS: tuple[str, ...] = (
    "requested_amount",
    "requested_term_months",
    "income",
    "other_income",
    "expenses",
    "housing_cost",
    "monthly_debt_payments",
    "existing_loans_count",
    "delinquency_count",
    "prior_defaults_count",
    "credit_history_length_months",
    "average_payment_delay_days",
    "bureau_score_mock",
    "job_tenure_months",
    "banking_relationship_months",
    "collateral_value",
    "has_guarantor",
    "loan_purpose",
    "education_level",
    "repeated_application_flag",
    "passport_series",
    "passport_number",
    "passport_issued_by",
    "passport_issued_date",
    "passport_department_code",
)

APPLICATION_REQUIRED_LINE_KEYS_SET: set[str] = set(APPLICATION_REQUIRED_LINE_KEYS)
