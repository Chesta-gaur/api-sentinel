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
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    with testing_session() as db:
        environment = Environment(name="Test Local", base_url="http://localhost:8000")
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
        db = testing_session()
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


def _create_case(client, endpoint_id, name, expected_status=200):
    response = client.post(
        "/test-cases/",
        json={
            "api_endpoint_id": endpoint_id,
            "name": name,
            "expected_status_code": expected_status,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_suite_crud_and_case_membership(api_client):
    client, endpoint_id = api_client
    case_id = _create_case(client, endpoint_id, "Suite member")

    created = client.post(
        "/test-suites/",
        json={"name": "Smoke suite", "description": "Core API checks"},
    )
    assert created.status_code == 201
    suite_id = created.json()["id"]
    assert created.json()["test_case_ids"] == []

    attached = client.post(f"/test-suites/{suite_id}/test-cases/{case_id}")
    assert attached.status_code == 200
    assert attached.json()["test_case_ids"] == [case_id]
    assert client.get("/test-suites/").json()[0]["name"] == "Smoke suite"
    assert client.get(f"/test-suites/{suite_id}").status_code == 200

    updated = client.put(
        f"/test-suites/{suite_id}",
        json={"name": "Updated smoke suite", "description": "Updated"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated smoke suite"

    detached = client.delete(f"/test-suites/{suite_id}/test-cases/{case_id}")
    assert detached.status_code == 200
    assert detached.json()["test_case_ids"] == []
    assert client.delete(f"/test-suites/{suite_id}").status_code == 204
    assert client.get(f"/test-suites/{suite_id}").status_code == 404


def test_suite_rejects_duplicates_and_missing_resources(api_client):
    client, endpoint_id = api_client
    first = client.post("/test-suites/", json={"name": "Unique suite"})
    duplicate = client.post("/test-suites/", json={"name": "Unique suite"})
    case_id = _create_case(client, endpoint_id, "Existing case")

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert client.get("/test-suites/999").status_code == 404
    assert client.post("/test-suites/999/test-cases/1").status_code == 404
    assert client.post(f"/test-suites/{first.json()['id']}/test-cases/999").status_code == 404
    assert client.delete(f"/test-suites/{first.json()['id']}/test-cases/{case_id}").status_code == 404
    assert client.post(f"/test-suites/{first.json()['id']}/execute").status_code == 400
    assert client.post("/test-suites/999/execute").status_code == 404


def test_execute_suite_persists_run_and_all_case_results(api_client, monkeypatch):
    client, endpoint_id = api_client
    passing_id = _create_case(client, endpoint_id, "Expected success", 200)
    failing_id = _create_case(client, endpoint_id, "Expected missing", 404)
    suite = client.post("/test-suites/", json={"name": "Mixed suite"}).json()
    for case_id in (passing_id, failing_id):
        response = client.post(f"/test-suites/{suite['id']}/test-cases/{case_id}")
        assert response.status_code == 200

    def fake_request(method, url, **kwargs):
        return httpx.Response(
            200,
            json={"status": "ok"},
            request=httpx.Request(method, url),
        )

    monkeypatch.setattr("app.services.execution_service.httpx.request", fake_request)
    executed = client.post(f"/test-suites/{suite['id']}/execute")

    assert executed.status_code == 200
    body = executed.json()
    assert body["status"] == "completed"
    assert body["total_tests"] == 2
    assert body["passed_tests"] == 1
    assert body["failed_tests"] == 1
    assert {result["test_case_id"] for result in body["results"]} == {
        passing_id,
        failing_id,
    }
    history = client.get(f"/test-runs/{body['test_run_id']}/results")
    assert history.status_code == 200
    assert len(history.json()) == 2
