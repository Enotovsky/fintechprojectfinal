from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.score_result import ScoreResult


class ScoreResultRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, score_result: ScoreResult) -> ScoreResult:
        self.db.add(score_result)
        self.db.commit()
        self.db.refresh(score_result)
        return score_result

    def latest_by_application(self, application_id: int) -> ScoreResult | None:
        stmt = (
            select(ScoreResult)
            .where(ScoreResult.application_id == application_id)
            .order_by(ScoreResult.created_at.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)
