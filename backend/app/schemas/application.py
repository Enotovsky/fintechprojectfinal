from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApplicationStatus, DecisionType, RiskBand


class ApplicationBase(BaseModel):
    requested_amount: float = Field(gt=0)
    requested_term_months: int = Field(ge=1, le=360)
    income: float = Field(gt=0)
    expenses: float = Field(ge=0)
    existing_loans_count: int = Field(ge=0, le=100)
    delinquency_count: int = Field(ge=0, le=100)
    prior_defaults_count: int = Field(ge=0, le=100)
    credit_history_length_months: int = Field(ge=0, le=1200)
    average_payment_delay_days: int = Field(ge=0, le=365)
    bureau_score_mock: int = Field(ge=300, le=900)
    repeated_application_flag: bool = False


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    requested_amount: float | None = Field(default=None, gt=0)
    requested_term_months: int | None = Field(default=None, ge=1, le=360)
    income: float | None = Field(default=None, gt=0)
    expenses: float | None = Field(default=None, ge=0)
    existing_loans_count: int | None = Field(default=None, ge=0, le=100)
    delinquency_count: int | None = Field(default=None, ge=0, le=100)
    prior_defaults_count: int | None = Field(default=None, ge=0, le=100)
    credit_history_length_months: int | None = Field(default=None, ge=0, le=1200)
    average_payment_delay_days: int | None = Field(default=None, ge=0, le=365)
    bureau_score_mock: int | None = Field(default=None, ge=300, le=900)
    repeated_application_flag: bool | None = None


class ApplicationResponse(ApplicationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    applicant_id: int
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    submitted_at: datetime | None


class ApplicationDecisionResponse(BaseModel):
    application_id: int
    decision: DecisionType
    pd: float
    score: int
    risk_band: RiskBand
    reason_codes: list[str]
    model_version: str
    created_at: datetime
