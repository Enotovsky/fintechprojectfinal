from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.application_repository import ApplicationRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.decision_repository import DecisionRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.feature_snapshot_repository import FeatureSnapshotRepository
from app.repositories.score_result_repository import ScoreResultRepository
from app.schemas.admin import (
    AdminApplicationDetail,
    AdminApplicationView,
    AuditLogView,
    FeatureSnapshotView,
    ScoreResultView,
)
from app.schemas.application import ApplicationResponse
from app.schemas.decision import DecisionResponse
from app.schemas.document import DocumentResponse


class AdminService:
    def __init__(self, db: Session) -> None:
        self.application_repository = ApplicationRepository(db)
        self.decision_repository = DecisionRepository(db)
        self.audit_repository = AuditRepository(db)
        self.document_repository = DocumentRepository(db)
        self.feature_snapshot_repository = FeatureSnapshotRepository(db)
        self.score_result_repository = ScoreResultRepository(db)

    def list_applications_overview(self) -> list[AdminApplicationView]:
        applications = self.application_repository.list_all(limit=500)
        output: list[AdminApplicationView] = []

        for app in applications:
            latest_decision = self.decision_repository.latest_by_application(app.id)
            output.append(
                AdminApplicationView(
                    application_id=app.id,
                    applicant_id=app.applicant_id,
                    status=app.status,
                    requested_amount=float(app.requested_amount),
                    requested_term_months=app.requested_term_months,
                    created_at=app.created_at,
                    latest_decision=latest_decision.decision if latest_decision else None,
                    latest_decision_at=latest_decision.created_at if latest_decision else None,
                )
            )
        return output

    def list_audit_logs(self, _actor: User) -> list[AuditLogView]:
        logs = self.audit_repository.list_recent(limit=500)
        return [
            AuditLogView(
                id=log.id,
                actor_user_id=log.actor_user_id,
                action=log.action,
                entity_name=log.entity_name,
                entity_id=log.entity_id,
                details=log.details,
                created_at=log.created_at,
            )
            for log in logs
        ]

    def get_application_detail(self, application_id: int) -> AdminApplicationDetail:
        application = self.application_repository.get_by_id(application_id)
        if application is None:
            from fastapi import HTTPException, status

            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        latest_decision = self.decision_repository.latest_by_application(application_id)
        latest_score = self.score_result_repository.latest_by_application(application_id)
        latest_feature_snapshot = self.feature_snapshot_repository.latest_by_application(application_id)
        documents = self.document_repository.list_by_application(application_id)
        audit_logs = self.audit_repository.list_by_entity("Application", str(application_id), limit=200)

        return AdminApplicationDetail(
            application=ApplicationResponse.model_validate(application),
            latest_decision=(
                DecisionResponse.model_validate(latest_decision) if latest_decision is not None else None
            ),
            latest_score_result=(
                ScoreResultView.model_validate(latest_score) if latest_score is not None else None
            ),
            latest_feature_snapshot=(
                FeatureSnapshotView.model_validate(latest_feature_snapshot)
                if latest_feature_snapshot is not None
                else None
            ),
            documents=[DocumentResponse.model_validate(item) for item in documents],
            audit_logs=[
                AuditLogView(
                    id=log.id,
                    actor_user_id=log.actor_user_id,
                    action=log.action,
                    entity_name=log.entity_name,
                    entity_id=log.entity_id,
                    details=log.details,
                    created_at=log.created_at,
                )
                for log in audit_logs
            ],
        )
