from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.core.config import settings
from app.ml.features import FEATURE_COLUMNS


def _generate_synthetic_dataset(size: int = 3000) -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(seed=42)

    income = rng.normal(3500, 1200, size=size).clip(500, 15000)
    other_income = rng.normal(450, 500, size=size).clip(0, 6000)
    total_income = income + other_income

    expenses = rng.normal(1800, 700, size=size).clip(100, 10000)
    housing_cost = rng.normal(700, 450, size=size).clip(0, 5000)
    monthly_debt_payments = rng.normal(450, 300, size=size).clip(0, 4000)

    requested_amount = rng.normal(15000, 8000, size=size).clip(500, 100000)
    requested_term_months = rng.integers(6, 84, size=size)
    collateral_value = rng.normal(22000, 12000, size=size).clip(0, 250000)

    frame = pd.DataFrame(
        {
            "age": rng.integers(18, 70, size=size),
            "income": income,
            "other_income": other_income,
            "total_income": total_income,
            "expenses": expenses,
            "housing_cost": housing_cost,
            "monthly_debt_payments": monthly_debt_payments,
            "requested_amount": requested_amount,
            "requested_term_months": requested_term_months,
            "existing_loans_count": rng.integers(0, 8, size=size),
            "delinquency_count": rng.integers(0, 8, size=size),
            "prior_defaults_count": rng.integers(0, 4, size=size),
            "credit_history_length_months": rng.integers(0, 240, size=size),
            "average_payment_delay_days": rng.integers(0, 90, size=size),
            "bureau_score_mock": rng.integers(300, 900, size=size),
            "job_tenure_months": rng.integers(0, 360, size=size),
            "banking_relationship_months": rng.integers(0, 480, size=size),
            "dependents_count": rng.integers(0, 6, size=size),
            "has_guarantor": rng.integers(0, 2, size=size),
            "repeated_application_flag": rng.integers(0, 2, size=size),
            "collateral_value": collateral_value,
            "loan_purpose_score": rng.choice([0.2, 0.25, 0.3, 0.4, 0.45, 0.5, 0.55], size=size),
            "education_level_score": rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.75, 0.95], size=size),
        }
    )

    frame["debt_to_income_ratio"] = frame["expenses"] / frame["total_income"].clip(lower=1.0)
    frame["fixed_obligations_ratio"] = (
        frame["housing_cost"] + frame["monthly_debt_payments"]
    ) / frame["total_income"].clip(lower=1.0)
    frame["loan_to_income_ratio"] = frame["requested_amount"] / frame["total_income"].clip(lower=1.0)
    frame["loan_to_collateral_ratio"] = frame["requested_amount"] / frame["collateral_value"].clip(lower=1.0)

    frame = frame[FEATURE_COLUMNS]

    # Probability-of-default proxy with finance-inspired signal contributions.
    logits = (
        2.8 * frame["debt_to_income_ratio"]
        + 1.2 * frame["fixed_obligations_ratio"]
        + 0.8 * frame["loan_to_income_ratio"]
        + 0.25 * frame["loan_to_collateral_ratio"]
        + 0.32 * frame["prior_defaults_count"]
        + 0.16 * frame["delinquency_count"]
        + 0.06 * frame["existing_loans_count"]
        - 0.003 * frame["bureau_score_mock"]
        - 0.0035 * frame["credit_history_length_months"]
        - 0.0020 * frame["job_tenure_months"]
        - 0.0010 * frame["banking_relationship_months"]
        - 0.55 * frame["has_guarantor"]
        + 0.65 * frame["loan_purpose_score"]
        + 0.40 * frame["education_level_score"]
    )
    pd_proxy = 1.0 / (1.0 + np.exp(-logits))
    y = pd.Series((rng.random(size=size) < pd_proxy).astype(int), name="default_flag")

    return frame, y


def train_and_save_model() -> str:
    x, y = _generate_synthetic_dataset()
    x_train, x_test, y_train, _ = train_test_split(x, y, test_size=0.2, random_state=42)

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=3000, solver="lbfgs")),
        ]
    )
    model.fit(x_train, y_train)

    model_version = f"logreg-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    artifact = {
        "model": model,
        "feature_columns": FEATURE_COLUMNS,
        "model_version": model_version,
    }

    model_path = Path(settings.MODEL_PATH)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)

    return str(model_path)


if __name__ == "__main__":
    saved_path = train_and_save_model()
    print(f"Model saved to: {saved_path}")
