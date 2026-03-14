from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ApplicationStatus, DecisionType, RiskBand
from app.schemas.application import ApplicationResponse
from app.schemas.decision import DecisionResponse
from app.schemas.document import DocumentResponse


class AdminApplicationView(BaseModel):
    application_id: int
    applicant_id: int
    status: ApplicationStatus
    requested_amount: float
    requested_term_months: int
    created_at: datetime
    latest_decision: DecisionType | None
    latest_decision_at: datetime | None


class AuditLogView(BaseModel):
    id: int
    actor_user_id: int | None
    action: str
    entity_name: str
    entity_id: str
    details: dict[str, str | int | float | bool | list[str] | None]
    created_at: datetime


class ScoreResultView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    pd: float
    score: int
    risk_band: RiskBand
    model_version: str
    created_at: datetime


class FeatureSnapshotView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    features: dict[str, float | int | bool]
    model_version: str
    created_at: datetime


class AdminApplicationDetail(BaseModel):
    application: ApplicationResponse
    latest_decision: DecisionResponse | None
    latest_score_result: ScoreResultView | None
    latest_feature_snapshot: FeatureSnapshotView | None
    documents: list[DocumentResponse]
    audit_logs: list[AuditLogView]
