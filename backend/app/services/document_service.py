from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.audit_log import AuditLog
from app.models.document import Document
from app.models.enums import ApplicationStatus, DocumentType
from app.models.user import User
from app.repositories.applicant_repository import ApplicantRepository
from app.repositories.application_repository import ApplicationRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.document_repository import DocumentRepository
from app.services.application_line_requirements import APPLICATION_REQUIRED_LINE_KEYS_SET

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class DocumentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applicant_repository = ApplicantRepository(db)
        self.application_repository = ApplicationRepository(db)
        self.document_repository = DocumentRepository(db)
        self.audit_repository = AuditRepository(db)

    def _resolve_owned_application(self, user: User, application_id: int) -> int:
        applicant = self.applicant_repository.get_by_user_id(user.id)
        if applicant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")

        application = self.application_repository.get_by_id(application_id)
        if application is None or application.applicant_id != applicant.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        if application.status not in {ApplicationStatus.DRAFT, ApplicationStatus.SUBMITTED}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Documents can be uploaded only for draft or submitted applications",
            )

        return application.id

    def upload_document(
        self,
        user: User,
        application_id: int,
        document_type: DocumentType,
        application_line_key: str,
        is_signed: bool,
        file: UploadFile,
    ) -> Document:
        owned_application_id = self._resolve_owned_application(user, application_id)

        normalized_line_key = application_line_key.strip()
        if normalized_line_key not in APPLICATION_REQUIRED_LINE_KEYS_SET:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported application_line_key: {normalized_line_key}",
            )
        if not is_signed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only signed documents are allowed for application lines",
            )

        suffix = Path(file.filename or "document").suffix.lower()
        stored_filename = f"{uuid4().hex}{suffix}"
        upload_path = settings.upload_path
        upload_path.mkdir(parents=True, exist_ok=True)
        target_path = upload_path / stored_filename

        total_bytes = 0
        with target_path.open("wb") as out_file:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_BYTES:
                    target_path.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="File size exceeds 10 MB limit",
                    )
                out_file.write(chunk)

        document = Document(
            application_id=owned_application_id,
            document_type=document_type,
            original_filename=file.filename or "document",
            stored_filename=stored_filename,
            content_type=file.content_type or "application/octet-stream",
            application_line_key=normalized_line_key,
            is_signed=is_signed,
        )
        created = self.document_repository.create(document)

        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="DOCUMENT_UPLOADED",
                entity_name="Document",
                entity_id=str(created.id),
                details={
                    "application_id": owned_application_id,
                    "document_type": document_type.value,
                    "application_line_key": normalized_line_key,
                    "is_signed": is_signed,
                    "stored_filename": stored_filename,
                },
            )
        )
        return created

    def list_documents(self, user: User, application_id: int) -> list[Document]:
        owned_application_id = self._resolve_owned_application(user, application_id)
        return self.document_repository.list_by_application(owned_application_id)
