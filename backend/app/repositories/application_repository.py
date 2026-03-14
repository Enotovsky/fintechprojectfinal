from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application


class ApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, application_id: int) -> Application | None:
        return self.db.get(Application, application_id)

    def list_by_applicant(self, applicant_id: int) -> list[Application]:
        stmt = (
            select(Application)
            .where(Application.applicant_id == applicant_id)
            .order_by(Application.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def list_all(self, limit: int = 200) -> list[Application]:
        stmt = select(Application).order_by(Application.created_at.desc()).limit(limit)
        return list(self.db.scalars(stmt).all())

    def create(self, application: Application) -> Application:
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def update(self, application: Application) -> Application:
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def delete(self, application: Application) -> None:
        self.db.delete(application)
        self.db.commit()
