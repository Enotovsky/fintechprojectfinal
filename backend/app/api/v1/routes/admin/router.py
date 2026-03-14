from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import require_roles
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.admin import AdminApplicationDetail, AdminApplicationView, AuditLogView
from app.services.admin_service import AdminService

router = APIRouter()


@router.get("/applications", response_model=list[AdminApplicationView])
def list_applications_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CREDIT_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN)
    ),
) -> list[AdminApplicationView]:
    service = AdminService(db)
    return service.list_applications_overview()


@router.get("/applications/{application_id}", response_model=AdminApplicationDetail)
def get_application_detail(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CREDIT_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN)
    ),
) -> AdminApplicationDetail:
    service = AdminService(db)
    return service.get_application_detail(application_id)


@router.get("/audit-logs", response_model=list[AuditLogView])
def list_recent_audit_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CREDIT_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN)
    ),
) -> list[AuditLogView]:
    service = AdminService(db)
    return service.list_audit_logs(current_user)
