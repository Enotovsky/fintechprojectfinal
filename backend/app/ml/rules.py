from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleEvaluation:
    passed: bool
    reason_codes: list[str]


def evaluate_hard_rules(features: dict[str, float]) -> RuleEvaluation:
    reasons: list[str] = []

    if features["age"] <= 18:
        reasons.append("RULE_AGE_UNDER_18")

    if features["income"] <= 0:
        reasons.append("RULE_NON_POSITIVE_INCOME")

    if features["debt_to_income_ratio"] > 0.70:
        reasons.append("RULE_DTI_TOO_HIGH")

    if features["fixed_obligations_ratio"] > 0.85:
        reasons.append("RULE_FIXED_OBLIGATIONS_TOO_HIGH")

    if features["prior_defaults_count"] >= 3:
        reasons.append("RULE_TOO_MANY_PRIOR_DEFAULTS")

    if features["delinquency_count"] >= 10:
        reasons.append("RULE_EXCESSIVE_DELINQUENCIES")

    if features["bureau_score_mock"] < 350:
        reasons.append("RULE_BUREAU_SCORE_CRITICAL")

    if features["loan_to_collateral_ratio"] > 1.25 and features["has_guarantor"] < 1:
        reasons.append("RULE_INSUFFICIENT_COLLATERAL_WITHOUT_GUARANTOR")

    return RuleEvaluation(passed=len(reasons) == 0, reason_codes=reasons)
