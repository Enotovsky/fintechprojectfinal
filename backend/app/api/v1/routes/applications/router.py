from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import require_roles
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationUpdate
from app.services.application_service import ApplicationService

router = APIRouter()


@router.get("/me", response_model=list[ApplicationResponse])
def list_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> list[ApplicationResponse]:
    service = ApplicationService(db)
    applications = service.list_my_applications(current_user)
    return [ApplicationResponse.model_validate(item) for item in applications]


@router.get("/me/{application_id}", response_model=ApplicationResponse)
def get_my_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicationResponse:
    service = ApplicationService(db)
    application = service.get_my_application(current_user, application_id)
    return ApplicationResponse.model_validate(application)


@router.post("/me", response_model=ApplicationResponse)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicationResponse:
    service = ApplicationService(db)
    application = service.create_application(current_user, payload)
    return ApplicationResponse.model_validate(application)


@router.patch("/me/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicationResponse:
    service = ApplicationService(db)
    application = service.update_application(current_user, application_id, payload)
    return ApplicationResponse.model_validate(application)


@router.post("/me/{application_id}/submit", response_model=ApplicationResponse)
def submit_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicationResponse:
    service = ApplicationService(db)
    application = service.submit_application(current_user, application_id)
    return ApplicationResponse.model_validate(application)


@router.delete("/me/{application_id}", status_code=204)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> None:
    service = ApplicationService(db)
    service.delete_application(current_user, application_id)
