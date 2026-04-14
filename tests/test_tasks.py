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


def test_task_crud_and_filtering(client):
    token = _register_and_authenticate(client, "task-owner@example.com", "task-owner")
    headers = {"Authorization": f"Bearer {token}"}

    project_response = client.post(
        "/api/v1/projects",
        json={"name": "Tasks Project", "description": "Contains tasks"},
        headers=headers,
    )
    project_id = project_response.json()["id"]

    create_task_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Ship MVP",
            "description": "Finish the task backend",
            "project_id": project_id,
            "priority": "high",
        },
        headers=headers,
    )
    assert create_task_response.status_code == 201
    task_id = create_task_response.json()["id"]

    list_response = client.get("/api/v1/tasks?priority=high", headers=headers)
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1

    update_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json={"status": "done"},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "done"

    delete_response = client.delete(f"/api/v1/tasks/{task_id}", headers=headers)
    assert delete_response.status_code == 204
