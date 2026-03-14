from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from app.core.config import settings
from app.models.enums import RiskBand


@dataclass(frozen=True)
class PredictionResult:
    pd: float
    score: int
    risk_band: RiskBand
    model_version: str


def _derive_score(pd_value: float) -> int:
    # PD in [0,1] -> score in [0,1000], higher score means lower risk.
    return int(round((1.0 - pd_value) * 1000))


def _derive_risk_band(pd_value: float) -> RiskBand:
    if pd_value < settings.DECISION_THRESH_APPROVE:
        return RiskBand.LOW
    if pd_value <= settings.DECISION_THRESH_MANUAL:
        return RiskBand.MEDIUM
    return RiskBand.HIGH


def _load_model_bundle(model_path: str) -> dict[str, Any]:
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Model artifact not found at '{model_path}'")

    bundle = joblib.load(path)
    if not isinstance(bundle, dict):
        raise ValueError("Model artifact has invalid format")
    return bundle


def predict_pd(features: dict[str, float]) -> PredictionResult:
    bundle = _load_model_bundle(settings.MODEL_PATH)

    model = bundle.get("model")
    feature_columns = bundle.get("feature_columns")
    model_version = str(bundle.get("model_version", "unknown"))

    if model is None or feature_columns is None:
        raise ValueError("Model artifact is missing required keys")

    frame = pd.DataFrame([{column: features[column] for column in feature_columns}])
    probabilities = model.predict_proba(frame)
    pd_value = float(probabilities[0][1])

    return PredictionResult(
        pd=pd_value,
        score=_derive_score(pd_value),
        risk_band=_derive_risk_band(pd_value),
        model_version=model_version,
    )
