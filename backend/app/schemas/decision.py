from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DecisionType, RiskBand


class DecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    decision: DecisionType
    reason_codes: list[str]
    reason_details: str | None
    model_version: str
    decided_by_user_id: int | None
    created_at: datetime


class ManualDecisionRequest(BaseModel):
    decision: DecisionType
    reason_details: str = Field(min_length=3, max_length=2000)


class ScoreSummary(BaseModel):
    pd: float
    score: int
    risk_band: RiskBand
