from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.applicant import Applicant


class ApplicantRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_user_id(self, user_id: int) -> Applicant | None:
        stmt = select(Applicant).where(Applicant.user_id == user_id)
        return self.db.scalar(stmt)

    def get_by_id(self, applicant_id: int) -> Applicant | None:
        return self.db.get(Applicant, applicant_id)

    def create(self, applicant: Applicant) -> Applicant:
        self.db.add(applicant)
        self.db.commit()
        self.db.refresh(applicant)
        return applicant

    def update(self, applicant: Applicant) -> Applicant:
        self.db.add(applicant)
        self.db.commit()
        self.db.refresh(applicant)
        return applicant
