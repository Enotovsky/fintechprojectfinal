from fastapi.testclient import TestClient


def test_register_login_and_me(client: TestClient) -> None:
    register_payload = {
        "email": "new.applicant@example.com",
        "full_name": "New Applicant",
        "password": "StrongPass123!",
    }

    register_response = client.post("/api/v1/auth/register", json=register_payload)
    assert register_response.status_code == 200
    register_data = register_response.json()
    assert "access_token" in register_data
    assert register_data["user"]["role"] == "APPLICANT"

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": register_payload["email"], "password": register_payload["password"]},
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    token = login_data["access_token"]

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["email"] == register_payload["email"]
    assert me_data["full_name"] == register_payload["full_name"]
