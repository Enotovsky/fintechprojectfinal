from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.feature_snapshot import FeatureSnapshot


class FeatureSnapshotRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, snapshot: FeatureSnapshot) -> FeatureSnapshot:
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)
        return snapshot

    def latest_by_application(self, application_id: int) -> FeatureSnapshot | None:
        stmt = (
            select(FeatureSnapshot)
            .where(FeatureSnapshot.application_id == application_id)
            .order_by(FeatureSnapshot.created_at.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)
