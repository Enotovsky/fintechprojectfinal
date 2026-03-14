from enum import StrEnum


class UserRole(StrEnum):
    APPLICANT = "APPLICANT"
    CREDIT_MANAGER = "CREDIT_MANAGER"
    RISK_ANALYST = "RISK_ANALYST"
    ADMIN = "ADMIN"


class ApplicationStatus(StrEnum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    DECIDED = "DECIDED"


class DecisionType(StrEnum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class RiskBand(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class DocumentType(StrEnum):
    PASSPORT = "PASSPORT"
    BANK_STATEMENT = "BANK_STATEMENT"
    INCOME_PROOF = "INCOME_PROOF"
    OTHER = "OTHER"
