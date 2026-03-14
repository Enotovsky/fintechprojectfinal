from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import require_roles
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.decision import DecisionResponse, ManualDecisionRequest
from app.services.decision_service import DecisionService

router = APIRouter()


@router.get("/{application_id}", response_model=list[DecisionResponse])
def list_decisions(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.APPLICANT,
            UserRole.CREDIT_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        )
    ),
) -> list[DecisionResponse]:
    service = DecisionService(db)
    decisions = service.list_application_decisions(current_user, application_id)
    return [DecisionResponse.model_validate(item) for item in decisions]


@router.post("/evaluate/{application_id}", response_model=DecisionResponse)
def evaluate_my_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.APPLICANT)),
) -> DecisionResponse:
    service = DecisionService(db)
    decision = service.evaluate_my_application(current_user, application_id)
    return DecisionResponse.model_validate(decision)


@router.post("/manual/{application_id}", response_model=DecisionResponse)
def manual_decision(
    application_id: int,
    payload: ManualDecisionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CREDIT_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN)
    ),
) -> DecisionResponse:
    service = DecisionService(db)
    decision = service.manual_decide(
        actor_user=current_user,
        application_id=application_id,
        decision_type=payload.decision,
        reason_details=payload.reason_details,
    )
    return DecisionResponse.model_validate(decision)
