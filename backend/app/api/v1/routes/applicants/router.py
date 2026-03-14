from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user, require_roles
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.applicant import ApplicantCreate, ApplicantResponse, ApplicantUpdate
from app.services.applicant_service import ApplicantService

router = APIRouter()


@router.get("/me", response_model=ApplicantResponse)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicantResponse:
    service = ApplicantService(db)
    profile = service.get_my_profile(current_user)
    return ApplicantResponse.model_validate(profile)


@router.post("/me", response_model=ApplicantResponse)
def create_my_profile(
    payload: ApplicantCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicantResponse:
    service = ApplicantService(db)
    profile = service.create_profile(current_user, payload)
    return ApplicantResponse.model_validate(profile)


@router.patch("/me", response_model=ApplicantResponse)
def update_my_profile(
    payload: ApplicantUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> ApplicantResponse:
    service = ApplicantService(db)
    profile = service.update_profile(current_user, payload)
    return ApplicantResponse.model_validate(profile)
