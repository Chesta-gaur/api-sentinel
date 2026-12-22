from types import SimpleNamespace

import httpx
import pytest
from pydantic import ValidationError

from app.schemas.api_endpoint import APIEndpointCreate
from app.services.execution_service import execute_api_test


@pytest.mark.parametrize(
    "auth_type,auth_config,expected_auth,expected_header",
    [
        ("none", None, None, None),
        (
            "bearer",
            {"token_env": "API_SENTINEL_TEST_TOKEN"},
            None,
            ("Authorization", "Bearer test-token"),
        ),
        (
            "basic",
            {"username": "demo", "password_env": "API_SENTINEL_TEST_PASSWORD"},
            ("demo", "test-password"),
            None,
        ),
        (
            "api_key",
            {"header_name": "X-API-Key", "value_env": "API_SENTINEL_TEST_KEY"},
            None,
            ("X-API-Key", "test-key"),
        ),
    ],
)
def test_execution_builds_request_configuration(
    monkeypatch,
    auth_type,
    auth_config,
    expected_auth,
    expected_header,
):
    monkeypatch.setenv("API_SENTINEL_TEST_TOKEN", "test-token")
    monkeypatch.setenv("API_SENTINEL_TEST_PASSWORD", "test-password")
    monkeypatch.setenv("API_SENTINEL_TEST_KEY", "test-key")
    captured = {}

    def fake_request(**kwargs):
        captured.update(kwargs)
        return httpx.Response(
            200,
            json={"status": "ok"},
            request=httpx.Request(kwargs["method"], kwargs["url"]),
        )

    monkeypatch.setattr("app.services.execution_service.httpx.request", fake_request)
    endpoint = SimpleNamespace(
        method="POST",
        url="/users",
        headers={"Accept": "application/json"},
        query_params={"include": "profile"},
        request_body={"name": "Chesta"},
        auth_type=auth_type,
        auth_config=auth_config,
    )
    environment = SimpleNamespace(base_url="http://localhost:8000")
    test_case = SimpleNamespace(
        id=1,
        expected_status_code=200,
        expected_response=None,
        expected_headers=None,
        max_response_time_ms=None,
    )

    result = execute_api_test(endpoint, environment, test_case)

    assert result["passed"] is True
    assert captured["url"] == "http://localhost:8000/users"
    assert captured["headers"]["Accept"] == "application/json"
    assert captured["params"] == {"include": "profile"}
    assert captured["json"] == {"name": "Chesta"}
    assert captured["auth"] == expected_auth
    if expected_header is not None:
        assert captured["headers"][expected_header[0]] == expected_header[1]


def test_missing_auth_secret_returns_safe_failure(monkeypatch):
    monkeypatch.delenv("API_SENTINEL_MISSING_TOKEN", raising=False)
    endpoint = SimpleNamespace(
        method="GET",
        url="/users/1",
        headers={},
        query_params=None,
        request_body=None,
        auth_type="bearer",
        auth_config={"token_env": "API_SENTINEL_MISSING_TOKEN"},
    )
    environment = SimpleNamespace(base_url="http://localhost:8000")
    test_case = SimpleNamespace(
        id=1,
        expected_status_code=200,
        expected_response=None,
        expected_headers=None,
        max_response_time_ms=None,
    )

    result = execute_api_test(endpoint, environment, test_case)

    assert result["passed"] is False
    assert result["error"] == "Bearer token environment variable is not set"
    assert result["actual_status_code"] is None


def test_endpoint_schema_rejects_secret_header_values():
    with pytest.raises(ValidationError):
        APIEndpointCreate(
            environment_id=1,
            name="Unsafe Header Example",
            method="GET",
            url="/users/1",
            headers={"Authorization": "do-not-store-this"},
        )
