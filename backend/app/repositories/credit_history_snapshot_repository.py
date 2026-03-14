from sqlalchemy.orm import Session

from app.models.credit_history_snapshot import CreditHistorySnapshot


class CreditHistorySnapshotRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, snapshot: CreditHistorySnapshot) -> CreditHistorySnapshot:
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)
        return snapshot
