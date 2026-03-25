from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_password_hash
from app.ml.train_model import train_and_save_model
from app.models.enums import UserRole
from app.models.user import User
from app.services.application_line_requirements import APPLICATION_REQUIRED_LINE_KEYS


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register_and_prepare_applicant(client: TestClient) -> tuple[str, int]:
    register_payload = {
        "email": "scoring.user@example.com",
        "full_name": "Scoring User",
        "password": "StrongPass123!",
    }
    register_response = client.post("/api/v1/auth/register", json=register_payload)
    assert register_response.status_code == 200
    token = register_response.json()["access_token"]

    profile_payload = {
        "phone": "+1234567890",
        "address": "42 Risk Street",
        "age": 33,
        "dependents_count": 1,
        "employment_status": "EMPLOYED",
    }
    profile_response = client.post(
        "/api/v1/applicants/me",
        json=profile_payload,
        headers=_auth_headers(token),
    )
    assert profile_response.status_code == 200

    application_payload = {
        "requested_amount": 12000,
        "requested_term_months": 24,
        "income": 4000,
        "other_income": 500,
        "expenses": 1400,
        "housing_cost": 600,
        "monthly_debt_payments": 350,
        "existing_loans_count": 1,
        "delinquency_count": 0,
        "prior_defaults_count": 0,
        "credit_history_length_months": 48,
        "average_payment_delay_days": 3,
        "bureau_score_mock": 700,
        "job_tenure_months": 42,
        "banking_relationship_months": 60,
        "collateral_value": 18000,
        "has_guarantor": True,
        "loan_purpose": "AUTO",
        "education_level": "BACHELOR",
        "repeated_application_flag": False,
        "passport_series": "4510",
        "passport_number": "123456",
        "passport_issued_by": "MVD Moscow",
        "passport_issued_date": "2018-05-20",
        "passport_department_code": "770-001",
    }
    create_app_response = client.post(
        "/api/v1/applications/me",
        json=application_payload,
        headers=_auth_headers(token),
    )
    assert create_app_response.status_code == 200
    app_id = create_app_response.json()["id"]

    for line_key in APPLICATION_REQUIRED_LINE_KEYS:
        upload_response = client.post(
            "/api/v1/documents/me/upload",
            headers=_auth_headers(token),
            data={
                "application_id": str(app_id),
                "document_type": "OTHER",
                "application_line_key": line_key,
                "is_signed": "true",
            },
            files={"file": (f"{line_key}.txt", b"signed-content", "text/plain")},
        )
        assert upload_response.status_code == 200

    return token, app_id


def _create_admin_user(db_session: Session) -> User:
    admin = User(
        email="admin@example.com",
        full_name="Admin User",
        hashed_password=get_password_hash("AdminPass123!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


def test_applicant_scoring_flow(client: TestClient) -> None:
    model_path = Path("backend/tests/.tmp_model.joblib")
    model_path.parent.mkdir(parents=True, exist_ok=True)

    original_model_path = settings.MODEL_PATH
    settings.MODEL_PATH = str(model_path)
    try:
        train_and_save_model()

        token, app_id = _register_and_prepare_applicant(client)

        submit_response = client.post(
            f"/api/v1/applications/me/{app_id}/submit",
            headers=_auth_headers(token),
        )
        assert submit_response.status_code == 200
        assert submit_response.json()["status"] == "SUBMITTED"

        evaluate_response = client.post(
            f"/api/v1/decisions/evaluate/{app_id}",
            headers=_auth_headers(token),
        )
        assert evaluate_response.status_code == 200
        decision = evaluate_response.json()
        assert decision["decision"] in {"APPROVE", "REJECT", "MANUAL_REVIEW"}
        assert isinstance(decision["reason_codes"], list)

        list_decisions_response = client.get(
            f"/api/v1/decisions/{app_id}",
            headers=_auth_headers(token),
        )
        assert list_decisions_response.status_code == 200
        assert len(list_decisions_response.json()) >= 1
    finally:
        settings.MODEL_PATH = original_model_path
        if model_path.exists():
            model_path.unlink()


def test_admin_can_open_application_detail_and_set_manual_decision(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = _create_admin_user(db_session)
    admin_login_response = client.post(
        "/api/v1/auth/login",
        json={"email": admin.email, "password": "AdminPass123!"},
    )
    assert admin_login_response.status_code == 200
    admin_token = admin_login_response.json()["access_token"]

    applicant_token, app_id = _register_and_prepare_applicant(client)
    submit_response = client.post(
        f"/api/v1/applications/me/{app_id}/submit",
        headers=_auth_headers(applicant_token),
    )
    assert submit_response.status_code == 200

    detail_response = client.get(
        f"/api/v1/admin/applications/{app_id}",
        headers=_auth_headers(admin_token),
    )
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["application"]["id"] == app_id
    assert len(detail["documents"]) == len(APPLICATION_REQUIRED_LINE_KEYS)

    manual_response = client.post(
        f"/api/v1/decisions/manual/{app_id}",
        headers=_auth_headers(admin_token),
        json={
            "decision": "MANUAL_REVIEW",
            "reason_details": "Needs analyst confirmation.",
        },
    )
    assert manual_response.status_code == 200
    assert manual_response.json()["decision"] == "MANUAL_REVIEW"
