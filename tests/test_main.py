from fastapi.testclient import TestClient


def test_health_reports_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "app": "test-app"}


def test_cors_allows_only_configured_origins(client: TestClient) -> None:
    allowed = client.get("/health", headers={"Origin": "https://frontend.example"})
    other = client.get("/health", headers={"Origin": "https://evil.example"})

    header = "access-control-allow-origin"
    assert allowed.headers[header] == "https://frontend.example"
    assert header not in other.headers
