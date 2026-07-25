from fastapi.testclient import TestClient
import pytest

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def _login(client: TestClient, username: str, password: str):
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_gpu_status_requires_auth_and_returns_data(client):
    unauth = client.get("/api/gpus")
    assert unauth.status_code == 401

    token = _login(client, "viewer", "viewer123")
    response = client.get("/api/gpus", headers={"Authorization": "Bearer " + token})
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_recommendations_require_admin(client):
    viewer_token = _login(client, "viewer", "viewer123")
    payload = {
        "required_memory_gb": 12,
        "expected_gpu_utilization": 60,
        "expected_duration_min": 45,
        "priority": "medium",
        "job_type": "training",
    }

    forbidden = client.post(
        "/api/recommendations",
        json=payload,
        headers={"Authorization": "Bearer " + viewer_token},
    )
    assert forbidden.status_code == 403

    admin_token = _login(client, "admin", "admin123")
    ok = client.post(
        "/api/recommendations",
        json=payload,
        headers={"Authorization": "Bearer " + admin_token},
    )
    assert ok.status_code == 200
    assert "recommendations" in ok.json()
    if ok.json()["recommendations"]:
        assert len(ok.json()["recommendations"][0]["top_reasons"]) == 2


def test_trust_proof_metrics_endpoint(client):
    token = _login(client, "viewer", "viewer123")
    response = client.get("/api/insights/trust-proof", headers={"Authorization": "Bearer " + token})
    assert response.status_code == 200
    data = response.json()
    assert "outcome_check" in data
    assert "baseline_comparison" in data
    assert "reason_cards" in data
