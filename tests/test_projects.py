from app.core.security import create_access_token


def _register_and_authenticate(client, email: str, username: str) -> str:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "full_name": username,
            "password": "strong-password",
        },
    )
    return response.json()["access_token"]


def test_project_crud_flow(client):
    token = _register_and_authenticate(client, "project@example.com", "project-user")
    headers = {"Authorization": f"Bearer {token}"}

    create_response = client.post(
        "/api/v1/projects",
        json={"name": "Project Alpha", "description": "First project"},
        headers=headers,
    )
    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    list_response = client.get("/api/v1/projects", headers=headers)
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1

    update_response = client.put(
        f"/api/v1/projects/{project_id}",
        json={"name": "Project Beta"},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Project Beta"

    delete_response = client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert delete_response.status_code == 204


def test_admin_can_list_users(client, admin_user):
    token = create_access_token(str(admin_user.id))
    response = client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
