def test_health_endpoint_returns_status(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert "status" in response.json()
