from app.core.security import create_access_token


def test_register_and_login_flow(client):
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "username": "user1",
            "full_name": "User One",
            "password": "strong-password",
        },
    )
    assert register_response.status_code == 201
    register_payload = register_response.json()
    assert "access_token" in register_payload
    assert "refresh_token" in register_payload

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "strong-password"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["token_type"] == "bearer"


def test_me_endpoint_returns_current_user(client):
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "me@example.com",
            "username": "me-user",
            "full_name": "Me User",
            "password": "strong-password",
        },
    )
    token = register_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"


def test_refresh_requires_refresh_token(client):
    access_token = create_access_token("1")
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": access_token},
    )
    assert response.status_code == 401
