from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApplicationStatus, DecisionType, RiskBand

LoanPurpose = Literal[
    "PERSONAL",
    "AUTO",
    "MORTGAGE",
    "EDUCATION",
    "BUSINESS",
    "MEDICAL",
    "OTHER",
]
EducationLevel = Literal[
    "NONE",
    "SECONDARY",
    "VOCATIONAL",
    "BACHELOR",
    "MASTER",
    "DOCTORATE",
    "OTHER",
]


class ApplicationBase(BaseModel):
    requested_amount: float = Field(gt=0)
    requested_term_months: int = Field(ge=1, le=360)
    income: float = Field(gt=0)
    other_income: float = Field(default=0, ge=0)
    expenses: float = Field(ge=0)
    housing_cost: float = Field(default=0, ge=0)
    monthly_debt_payments: float = Field(default=0, ge=0)
    existing_loans_count: int = Field(ge=0, le=100)
    delinquency_count: int = Field(ge=0, le=100)
    prior_defaults_count: int = Field(ge=0, le=100)
    credit_history_length_months: int = Field(ge=0, le=1200)
    average_payment_delay_days: int = Field(ge=0, le=365)
    bureau_score_mock: int = Field(ge=300, le=900)
    job_tenure_months: int = Field(default=0, ge=0, le=600)
    banking_relationship_months: int = Field(default=0, ge=0, le=1200)
    collateral_value: float = Field(default=0, ge=0)
    has_guarantor: bool = False
    loan_purpose: LoanPurpose = "OTHER"
    education_level: EducationLevel = "OTHER"
    repeated_application_flag: bool = False

    passport_series: str = Field(min_length=2, max_length=16)
    passport_number: str = Field(min_length=2, max_length=16)
    passport_issued_by: str = Field(min_length=3, max_length=255)
    passport_issued_date: date
    passport_department_code: str = Field(min_length=3, max_length=16)


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    requested_amount: float | None = Field(default=None, gt=0)
    requested_term_months: int | None = Field(default=None, ge=1, le=360)
    income: float | None = Field(default=None, gt=0)
    other_income: float | None = Field(default=None, ge=0)
    expenses: float | None = Field(default=None, ge=0)
    housing_cost: float | None = Field(default=None, ge=0)
    monthly_debt_payments: float | None = Field(default=None, ge=0)
    existing_loans_count: int | None = Field(default=None, ge=0, le=100)
    delinquency_count: int | None = Field(default=None, ge=0, le=100)
    prior_defaults_count: int | None = Field(default=None, ge=0, le=100)
    credit_history_length_months: int | None = Field(default=None, ge=0, le=1200)
    average_payment_delay_days: int | None = Field(default=None, ge=0, le=365)
    bureau_score_mock: int | None = Field(default=None, ge=300, le=900)
    job_tenure_months: int | None = Field(default=None, ge=0, le=600)
    banking_relationship_months: int | None = Field(default=None, ge=0, le=1200)
    collateral_value: float | None = Field(default=None, ge=0)
    has_guarantor: bool | None = None
    loan_purpose: LoanPurpose | None = None
    education_level: EducationLevel | None = None
    repeated_application_flag: bool | None = None

    passport_series: str | None = Field(default=None, min_length=2, max_length=16)
    passport_number: str | None = Field(default=None, min_length=2, max_length=16)
    passport_issued_by: str | None = Field(default=None, min_length=3, max_length=255)
    passport_issued_date: date | None = None
    passport_department_code: str | None = Field(default=None, min_length=3, max_length=16)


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
