from fastapi import APIRouter

from app.api.v1.routes.admin.router import router as admin_router
from app.api.v1.routes.applicants.router import router as applicants_router
from app.api.v1.routes.applications.router import router as applications_router
from app.api.v1.routes.audit.router import router as audit_router
from app.api.v1.routes.auth.router import router as auth_router
from app.api.v1.routes.decisions.router import router as decisions_router
from app.api.v1.routes.documents.router import router as documents_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(applicants_router, prefix="/applicants", tags=["applicants"])
api_router.include_router(applications_router, prefix="/applications", tags=["applications"])
api_router.include_router(documents_router, prefix="/documents", tags=["documents"])
api_router.include_router(decisions_router, prefix="/decisions", tags=["decisions"])
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])
api_router.include_router(audit_router, prefix="/audit", tags=["audit"])
