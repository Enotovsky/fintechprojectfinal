from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps.auth import require_roles
from app.db.session import get_db
from app.models.enums import DocumentType, UserRole
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.document_service import DocumentService

router = APIRouter()


@router.post("/me/upload", response_model=DocumentResponse)
def upload_document(
    application_id: int = Form(...),
    document_type: DocumentType = Form(...),
    application_line_key: str = Form(...),
    is_signed: bool = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> DocumentResponse:
    service = DocumentService(db)
    document = service.upload_document(
        user=current_user,
        application_id=application_id,
        document_type=document_type,
        application_line_key=application_line_key,
        is_signed=is_signed,
        file=file,
    )
    return DocumentResponse.model_validate(document)


@router.get("/me/{application_id}", response_model=list[DocumentResponse])
def list_documents(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> list[DocumentResponse]:
    service = DocumentService(db)
    documents = service.list_documents(current_user, application_id)
    return [DocumentResponse.model_validate(item) for item in documents]
