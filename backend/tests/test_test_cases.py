import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models import APIEndpoint, Environment


@pytest.fixture
def api_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    with TestingSessionLocal() as db:
        environment = Environment(
            name="Test Local",
            base_url="http://localhost:8000",
        )
        db.add(environment)
        db.flush()

        endpoint = APIEndpoint(
            environment_id=environment.id,
            name="Get Demo User",
            method="GET",
            url="/users/101",
        )
        db.add(endpoint)
        db.commit()
        endpoint_id = endpoint.id

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, endpoint_id
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def test_create_test_case_with_optional_fields(api_client):
    client, endpoint_id = api_client
    payload = {
        "api_endpoint_id": endpoint_id,
        "name": "Valid User Test",
        "description": "Check the user response",
        "expected_status_code": 200,
        "expected_response": {"name": "Chesta"},
        "expected_headers": {"content-type": "application/json"},
    }

    response = client.post("/test-cases/", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["description"] == payload["description"]
    assert body["expected_response"] == payload["expected_response"]
    assert body["expected_headers"] == payload["expected_headers"]


def test_create_test_case_without_optional_fields(api_client):
    client, endpoint_id = api_client
    response = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Not Found Test",
            "expected_status_code": 404,
        },
    )

    assert response.status_code == 201
    assert response.json()["expected_response"] is None
    assert response.json()["expected_headers"] is None


def test_list_and_filter_test_cases_by_endpoint(api_client):
    client, endpoint_id = api_client
    for name, status_code in (("Valid User", 200), ("Missing User", 404)):
        response = client.post(
            "/test-cases/",
            json={
                "api_endpoint_id": endpoint_id,
                "name": name,
                "expected_status_code": status_code,
            },
        )
        assert response.status_code == 201

    all_response = client.get("/test-cases/")
    filtered_response = client.get(f"/test-cases/by-api/{endpoint_id}")

    assert all_response.status_code == 200
    assert len(all_response.json()) == 2
    assert filtered_response.status_code == 200
    assert {case["name"] for case in filtered_response.json()} == {
        "Valid User",
        "Missing User",
    }


def test_get_test_case_by_id_and_missing_ids(api_client):
    client, endpoint_id = api_client
    created = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Valid User",
            "expected_status_code": 200,
        },
    )
    test_case_id = created.json()["id"]

    found = client.get(f"/test-cases/{test_case_id}")
    missing_case = client.get("/test-cases/999")
    missing_endpoint = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": 999,
            "name": "Invalid Parent Test",
            "expected_status_code": 200,
        },
    )
    missing_endpoint_filter = client.get("/test-cases/by-api/999")

    assert found.status_code == 200
    assert found.json()["id"] == test_case_id
    assert missing_case.status_code == 404
    assert missing_endpoint.status_code == 404
    assert missing_endpoint.json()["detail"] == "API endpoint not found"
    assert missing_endpoint_filter.status_code == 404



def test_execute_test_case_passes_when_status_matches(api_client, monkeypatch):
    client, endpoint_id = api_client
    created = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Healthy User",
            "expected_status_code": 200,
        },
    )
    test_case_id = created.json()["id"]

    def fake_request(method, url, **kwargs):
        assert method == "GET"
        assert url == "http://localhost:8000/users/101"
        assert kwargs["timeout"] == 10.0
        assert kwargs["follow_redirects"] is False
        return httpx.Response(
            200,
            json={"id": 101, "name": "Chesta"},
            request=httpx.Request(method, url),
        )

    monkeypatch.setattr("app.services.execution_service.httpx.request", fake_request)
    response = client.post(f"/test-cases/{test_case_id}/execute")

    assert response.status_code == 200
    assert response.json()["passed"] is True
    assert response.json()["actual_status_code"] == 200
    assert response.json()["response_body"]["id"] == 101
    assert response.json()["error"] is None


def test_execute_test_case_reports_status_mismatch(api_client, monkeypatch):
    client, endpoint_id = api_client
    created = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Intended Failure",
            "expected_status_code": 404,
        },
    )
    test_case_id = created.json()["id"]
    monkeypatch.setattr(
        "app.services.execution_service.httpx.request",
        lambda **kwargs: httpx.Response(
            200,
            json={"status": "healthy"},
            request=httpx.Request(kwargs["method"], kwargs["url"]),
        ),
    )

    response = client.post(f"/test-cases/{test_case_id}/execute")

    assert response.status_code == 200
    assert response.json()["passed"] is False
    assert response.json()["expected_status_code"] == 404
    assert response.json()["actual_status_code"] == 200


def test_execute_test_case_reports_request_error(api_client, monkeypatch):
    client, endpoint_id = api_client
    created = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Unavailable API",
            "expected_status_code": 200,
        },
    )
    test_case_id = created.json()["id"]

    def fail_request(method, url, **kwargs):
        request = httpx.Request(method, url)
        raise httpx.ConnectError("simulated connection failure", request=request)

    monkeypatch.setattr("app.services.execution_service.httpx.request", fail_request)
    response = client.post(f"/test-cases/{test_case_id}/execute")

    assert response.status_code == 200
    assert response.json()["passed"] is False
    assert response.json()["actual_status_code"] is None
    assert response.json()["error"] == "Request failed: ConnectError"


def test_execute_missing_test_case_returns_404(api_client):
    client, _ = api_client
    response = client.post("/test-cases/999/execute")

    assert response.status_code == 404
    assert response.json()["detail"] == "Test case not found"



def test_execution_is_saved_and_history_can_be_retrieved(api_client, monkeypatch):
    client, endpoint_id = api_client
    created = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": "Persisted Health Test",
            "expected_status_code": 200,
        },
    )
    test_case_id = created.json()["id"]

    def fake_request(method, url, **kwargs):
        return httpx.Response(
            200,
            json={"name": "Chesta", "access_token": "test-secret"},
            request=httpx.Request(method, url),
        )

    monkeypatch.setattr("app.services.execution_service.httpx.request", fake_request)
    execution = client.post(f"/test-cases/{test_case_id}/execute")

    assert execution.status_code == 200
    execution_body = execution.json()
    assert execution_body["test_run_id"] > 0
    assert execution_body["response_body"]["access_token"] == "[REDACTED]"

    run_id = execution_body["test_run_id"]
    run_response = client.get(f"/test-runs/{run_id}")
    run_results = client.get(f"/test-runs/{run_id}/results")
    all_runs = client.get("/test-runs/")
    all_results = client.get("/test-results/")
    saved_result = client.get(f"/test-results/{run_results.json()[0]['id']}")

    assert run_response.status_code == 200
    assert run_response.json()["status"] == "completed"
    assert run_response.json()["total_tests"] == 1
    assert run_response.json()["passed_tests"] == 1
    assert run_response.json()["failed_tests"] == 0
    assert run_results.status_code == 200
    assert run_results.json()[0]["status"] == "PASS"
    assert run_results.json()[0]["test_case_id"] == test_case_id
    assert run_results.json()[0]["response_body"]["access_token"] == "[REDACTED]"
    assert all_runs.status_code == 200
    assert len(all_runs.json()) == 1
    assert all_results.status_code == 200
    assert len(all_results.json()) == 1
    assert saved_result.status_code == 200


