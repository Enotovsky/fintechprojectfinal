from app.ml.rules import evaluate_hard_rules


def test_hard_rules_return_reasons_for_risky_profile() -> None:
    features = {
        "age": 30,
        "income": 2000,
        "expenses": 1800,
        "debt_to_income_ratio": 0.9,
        "fixed_obligations_ratio": 0.95,
        "requested_amount": 20000,
        "requested_term_months": 24,
        "loan_to_collateral_ratio": 1.5,
        "has_guarantor": 0,
        "existing_loans_count": 2,
        "delinquency_count": 11,
        "prior_defaults_count": 3,
        "credit_history_length_months": 12,
        "average_payment_delay_days": 35,
        "bureau_score_mock": 320,
        "dependents_count": 1,
        "repeated_application_flag": 1,
    }

    result = evaluate_hard_rules(features)

    assert result.passed is False
    assert "RULE_DTI_TOO_HIGH" in result.reason_codes
    assert "RULE_FIXED_OBLIGATIONS_TOO_HIGH" in result.reason_codes
    assert "RULE_TOO_MANY_PRIOR_DEFAULTS" in result.reason_codes
    assert "RULE_EXCESSIVE_DELINQUENCIES" in result.reason_codes
    assert "RULE_BUREAU_SCORE_CRITICAL" in result.reason_codes
    assert "RULE_INSUFFICIENT_COLLATERAL_WITHOUT_GUARANTOR" in result.reason_codes


def test_hard_rules_pass_for_stable_profile() -> None:
    features = {
        "age": 35,
        "income": 4500,
        "expenses": 1200,
        "debt_to_income_ratio": 0.27,
        "fixed_obligations_ratio": 0.31,
        "requested_amount": 8000,
        "requested_term_months": 18,
        "loan_to_collateral_ratio": 0.45,
        "has_guarantor": 1,
        "existing_loans_count": 1,
        "delinquency_count": 0,
        "prior_defaults_count": 0,
        "credit_history_length_months": 60,
        "average_payment_delay_days": 1,
        "bureau_score_mock": 740,
        "dependents_count": 0,
        "repeated_application_flag": 0,
    }

    result = evaluate_hard_rules(features)

    assert result.passed is True
    assert result.reason_codes == []
