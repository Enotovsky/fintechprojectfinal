from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.decision import Decision


class DecisionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, decision: Decision) -> Decision:
        self.db.add(decision)
        self.db.commit()
        self.db.refresh(decision)
        return decision

    def list_by_application(self, application_id: int) -> list[Decision]:
        stmt = (
            select(Decision)
            .where(Decision.application_id == application_id)
            .order_by(Decision.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def latest_by_application(self, application_id: int) -> Decision | None:
        stmt = (
            select(Decision)
            .where(Decision.application_id == application_id)
            .order_by(Decision.created_at.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)
