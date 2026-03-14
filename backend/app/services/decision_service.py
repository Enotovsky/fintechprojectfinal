from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.ml.features import build_features
from app.ml.inference import predict_pd
from app.ml.rules import evaluate_hard_rules
from app.models.audit_log import AuditLog
from app.models.credit_history_snapshot import CreditHistorySnapshot
from app.models.decision import Decision
from app.models.enums import ApplicationStatus, DecisionType, RiskBand, UserRole
from app.models.feature_snapshot import FeatureSnapshot
from app.models.score_result import ScoreResult
from app.models.user import User
from app.repositories.applicant_repository import ApplicantRepository
from app.repositories.application_repository import ApplicationRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.credit_history_snapshot_repository import CreditHistorySnapshotRepository
from app.repositories.decision_repository import DecisionRepository
from app.repositories.feature_snapshot_repository import FeatureSnapshotRepository
from app.repositories.score_result_repository import ScoreResultRepository


class DecisionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applicant_repository = ApplicantRepository(db)
        self.application_repository = ApplicationRepository(db)
        self.audit_repository = AuditRepository(db)
        self.decision_repository = DecisionRepository(db)
        self.feature_snapshot_repository = FeatureSnapshotRepository(db)
        self.score_result_repository = ScoreResultRepository(db)
        self.credit_history_snapshot_repository = CreditHistorySnapshotRepository(db)

    def _resolve_owned_application(self, user: User, application_id: int) -> tuple[int, int]:
        applicant = self.applicant_repository.get_by_user_id(user.id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")

        application = self.application_repository.get_by_id(application_id)
        if application is None or application.applicant_id != applicant.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        return applicant.id, application.id

    def list_application_decisions(self, actor_user: User, application_id: int) -> list[Decision]:
        application = self.application_repository.get_by_id(application_id)
        if application is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        if actor_user.role == UserRole.APPLICANT:
            applicant = self.applicant_repository.get_by_user_id(actor_user.id)
            if applicant is None or applicant.id != application.applicant_id:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        return self.decision_repository.list_by_application(application_id)

    def evaluate_my_application(self, user: User, application_id: int) -> Decision:
        applicant_id, owned_application_id = self._resolve_owned_application(user, application_id)
        application = self.application_repository.get_by_id(owned_application_id)
        if application is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        if application.status != ApplicationStatus.SUBMITTED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only submitted applications can be evaluated",
            )

        applicant = self.applicant_repository.get_by_id(applicant_id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")

        feature_bundle = build_features(application=application, applicant=applicant)
        hard_rules = evaluate_hard_rules(feature_bundle.features)

        if not hard_rules.passed:
            model_version = "rules-only-v1"
            pd_value = 1.0
            score_value = 0
            risk_band = RiskBand.HIGH
            decision_type = DecisionType.REJECT
            reason_codes = hard_rules.reason_codes
        else:
            prediction = predict_pd(feature_bundle.features)
            model_version = prediction.model_version
            pd_value = prediction.pd
            score_value = prediction.score
            risk_band = prediction.risk_band

            if pd_value < settings.DECISION_THRESH_APPROVE:
                decision_type = DecisionType.APPROVE
                reason_codes = ["PD_BELOW_APPROVE_THRESHOLD"]
            elif pd_value <= settings.DECISION_THRESH_MANUAL:
                decision_type = DecisionType.MANUAL_REVIEW
                reason_codes = ["PD_IN_MANUAL_REVIEW_RANGE"]
            else:
                decision_type = DecisionType.REJECT
                reason_codes = ["PD_ABOVE_REJECT_THRESHOLD"]

        self.credit_history_snapshot_repository.create(
            CreditHistorySnapshot(
                applicant_id=applicant.id,
                application_id=application.id,
                delinquency_count=application.delinquency_count,
                prior_defaults_count=application.prior_defaults_count,
                credit_history_length_months=application.credit_history_length_months,
                average_payment_delay_days=application.average_payment_delay_days,
                bureau_score_mock=application.bureau_score_mock,
            )
        )
        self.feature_snapshot_repository.create(
            FeatureSnapshot(
                application_id=application.id,
                features=feature_bundle.features,
                model_version=model_version,
            )
        )
        self.score_result_repository.create(
            ScoreResult(
                application_id=application.id,
                pd=pd_value,
                score=score_value,
                risk_band=risk_band,
                model_version=model_version,
            )
        )

        decision = self.decision_repository.create(
            Decision(
                application_id=application.id,
                decision=decision_type,
                reason_codes=reason_codes,
                reason_details=None,
                model_version=model_version,
                decided_by_user_id=None,
            )
        )

        application.status = (
            ApplicationStatus.UNDER_REVIEW
            if decision_type == DecisionType.MANUAL_REVIEW
            else ApplicationStatus.DECIDED
        )
        self.application_repository.update(application)

        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICATION_EVALUATED",
                entity_name="Application",
                entity_id=str(application.id),
                details={
                    "decision": decision_type.value,
                    "reason_codes": reason_codes,
                    "pd": pd_value,
                    "score": score_value,
                    "risk_band": risk_band.value,
                    "model_version": model_version,
                },
            )
        )
        return decision

    def manual_decide(
        self,
        actor_user: User,
        application_id: int,
        decision_type: DecisionType,
        reason_details: str,
    ) -> Decision:
        application = self.application_repository.get_by_id(application_id)
        if application is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        if application.status not in {ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Manual decisions are allowed only for submitted or under-review applications",
            )

        decision = self.decision_repository.create(
            Decision(
                application_id=application.id,
                decision=decision_type,
                reason_codes=["MANUAL_OVERRIDE"],
                reason_details=reason_details,
                model_version="manual-review-v1",
                decided_by_user_id=actor_user.id,
            )
        )

        application.status = (
            ApplicationStatus.UNDER_REVIEW
            if decision_type == DecisionType.MANUAL_REVIEW
            else ApplicationStatus.DECIDED
        )
        self.application_repository.update(application)

        self.audit_repository.create(
            AuditLog(
                actor_user_id=actor_user.id,
                action="MANUAL_DECISION_SET",
                entity_name="Application",
                entity_id=str(application.id),
                details={
                    "decision": decision_type.value,
                    "reason_details": reason_details,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            )
        )
        return decision
