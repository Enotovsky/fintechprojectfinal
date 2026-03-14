from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.applicant import Applicant
from app.models.audit_log import AuditLog
from app.models.user import User
from app.repositories.applicant_repository import ApplicantRepository
from app.repositories.audit_repository import AuditRepository
from app.schemas.applicant import ApplicantCreate, ApplicantUpdate


class ApplicantService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applicant_repository = ApplicantRepository(db)
        self.audit_repository = AuditRepository(db)

    def get_my_profile(self, user: User) -> Applicant:
        profile = self.applicant_repository.get_by_user_id(user.id)
        if profile is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Applicant profile not found")
        return profile

    def create_profile(self, user: User, payload: ApplicantCreate) -> Applicant:
        existing = self.applicant_repository.get_by_user_id(user.id)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Applicant profile already exists",
            )

        profile = Applicant(user_id=user.id, **payload.model_dump())
        created = self.applicant_repository.create(profile)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICANT_PROFILE_CREATED",
                entity_name="Applicant",
                entity_id=str(created.id),
                details={"user_id": user.id},
            )
        )
        return created

    def update_profile(self, user: User, payload: ApplicantUpdate) -> Applicant:
        profile = self.get_my_profile(user)
        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(profile, field, value)

        updated = self.applicant_repository.update(profile)
        self.audit_repository.create(
            AuditLog(
                actor_user_id=user.id,
                action="APPLICANT_PROFILE_UPDATED",
                entity_name="Applicant",
                entity_id=str(updated.id),
                details={"updated_fields": list(payload.model_dump(exclude_none=True).keys())},
            )
        )
        return updated
