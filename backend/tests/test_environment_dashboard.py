import httpx
import pytest
from pydantic import ValidationError

from app.schemas.environment import EnvironmentCreate


def test_environment_schema_defaults_allowlist_to_configured_base_host():
    environment = EnvironmentCreate(name="Local", base_url="http://localhost:8000")
    assert environment.allowed_hosts == ["localhost"]
    assert environment.enabled is True


def test_environment_schema_rejects_untrusted_http_and_host_mismatch():
    with pytest.raises(ValidationError):
        EnvironmentCreate(name="Unsafe", base_url="http://example.com")
    with pytest.raises(ValidationError):
        EnvironmentCreate(
            name="Mismatch",
            base_url="https://api.example.com",
            allowed_hosts=["other.example.com"],
        )


def test_environment_api_saves_enabled_and_allowlist(api_client):
    client, _ = api_client
    response = client.post(
        "/environments/",
        json={
            "name": "Staging Example",
            "base_url": "https://api.example.com",
            "allowed_hosts": ["api.example.com"],
            "enabled": False,
        },
    )
    assert response.status_code == 201
    assert response.json()["allowed_hosts"] == ["api.example.com"]
    assert response.json()["enabled"] is False


def test_dashboard_empty_state_and_aggregate_stats(api_client, monkeypatch):
    client, endpoint_id = api_client
    empty = client.get("/dashboard/summary")
    assert empty.status_code == 200
    assert empty.json() == {
        "total_apis": 1,
        "total_test_cases": 0,
        "total_runs": 0,
        "total_passed": 0,
        "total_failed": 0,
        "pass_percentage": 0.0,
    }

    case = client.post(
        "/test-cases/",
        json={"api_endpoint_id": endpoint_id, "name": "Dashboard pass", "expected_status_code": 200},
    ).json()

    def fake_request(method, url, **kwargs):
        return httpx.Response(200, json={"ok": True}, request=httpx.Request(method, url))

    monkeypatch.setattr("app.services.execution_service.httpx.request", fake_request)
    execution = client.post(f"/test-cases/{case['id']}/execute")
    assert execution.status_code == 200

    summary = client.get("/dashboard/summary").json()
    assert summary["total_apis"] == 1
    assert summary["total_test_cases"] == 1
    assert summary["total_runs"] == 1
    assert summary["total_passed"] == 1
    assert summary["total_failed"] == 0
    assert summary["pass_percentage"] == 100.0
    assert client.get("/dashboard/recent-runs").json()[0]["total_tests"] == 1
    assert client.get("/dashboard/pass-fail-summary").json() == {"passed": 1, "failed": 0}
    timing = client.get("/dashboard/response-time-summary").json()
    assert timing["average_ms"] is not None
    assert timing["minimum_ms"] is not None
    assert timing["maximum_ms"] is not None
    assert len(timing["recent_response_times_ms"]) == 1
