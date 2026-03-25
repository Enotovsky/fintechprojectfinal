from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.enums import ApplicationStatus
from app.models.user import User
from app.repositories.applicant_repository import ApplicantRepository
from app.repositories.application_repository import ApplicationRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.application import ApplicationCreate, ApplicationUpdate
from app.services.application_line_requirements import APPLICATION_REQUIRED_LINE_KEYS_SET


class ApplicationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applicant_repository = ApplicantRepository(db)
        self.application_repository = ApplicationRepository(db)
        self.document_repository = DocumentRepository(db)
        self.audit_repository = AuditRepository(db)

    def list_my_applications(self, user: User) -> list[Application]:
        applicant = self.applicant_repository.get_by_user_id(user.id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")
        return self.application_repository.list_by_applicant(applicant.id)

    def get_my_application(self, user: User, application_id: int) -> Application:
        applicant = self.applicant_repository.get_by_user_id(user.id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")

        application = self.application_repository.get_by_id(application_id)
        if application is None or application.applicant_id != applicant.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
        return application

    def create_application(self, user: User, payload: ApplicationCreate) -> Application:
        applicant = self.applicant_repository.get_by_user_id(user.id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")

        application = Application(applicant_id=applicant.id, **payload.model_dump())
        created = self.application_repository.create(application)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICATION_CREATED",
                entity_name="Application",
                entity_id=str(created.id),
                details={"applicant_id": applicant.id},
            )
        )
        return created

    def update_application(
        self,
        user: User,
        application_id: int,
        payload: ApplicationUpdate,
    ) -> Application:
        application = self.get_my_application(user, application_id)
        if application.status != ApplicationStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft applications can be updated",
            )

        updated_fields = payload.model_dump(exclude_none=True)
        for field, value in updated_fields.items():
            setattr(application, field, value)

        updated = self.application_repository.update(application)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICATION_UPDATED",
                entity_name="Application",
                entity_id=str(updated.id),
                details={"updated_fields": list(updated_fields.keys())},
            )
        )
        return updated

    def submit_application(self, user: User, application_id: int) -> Application:
        application = self.get_my_application(user, application_id)
        if application.status != ApplicationStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft applications can be submitted",
            )

        documents = self.document_repository.list_by_application(application.id)
        if not documents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one document must be uploaded before submission",
            )

        signed_line_keys = {
            document.application_line_key
            for document in documents
            if document.is_signed and document.application_line_key in APPLICATION_REQUIRED_LINE_KEYS_SET
        }
        missing_line_keys = APPLICATION_REQUIRED_LINE_KEYS_SET.difference(signed_line_keys)
        if missing_line_keys:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": "Signed documents are required for each application line before submission",
                    "missing_line_keys": sorted(missing_line_keys),
                },
            )

        application.status = ApplicationStatus.SUBMITTED
        application.submitted_at = datetime.now(timezone.utc)
        updated = self.application_repository.update(application)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICATION_SUBMITTED",
                entity_name="Application",
                entity_id=str(updated.id),
                details={"status": updated.status.value},
            )
        )
        return updated

    def delete_application(self, user: User, application_id: int) -> None:
        application = self.get_my_application(user, application_id)
        if application.status != ApplicationStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft applications can be deleted",
            )

        self.application_repository.delete(application)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICATION_DELETED",
                entity_name="Application",
                entity_id=str(application_id),
                details={"deleted": True},
            )
        )
