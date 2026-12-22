from types import SimpleNamespace

import httpx

from app.services.assertion_service import validate_response


def test_validate_response_accepts_matching_nested_json_headers_and_time():
    response = httpx.Response(
        200,
        json={"user": {"id": 101, "name": "Chesta"}, "active": True},
        headers={"content-type": "application/json; charset=utf-8"},
        request=httpx.Request("GET", "http://example.test/users/101"),
    )
    test_case = SimpleNamespace(
        expected_status_code=200,
        expected_response={"user": {"id": 101}},
        expected_headers={"Content-Type": "application/json"},
        max_response_time_ms=500,
    )

    assert validate_response(response, test_case, response_time_ms=120) == []


def test_validate_response_reports_status_json_header_and_slow_response():
    response = httpx.Response(
        201,
        json={"user": {"name": "Wrong"}},
        headers={"content-type": "application/json"},
        request=httpx.Request("GET", "http://example.test/users/101"),
    )
    test_case = SimpleNamespace(
        expected_status_code=200,
        expected_response={"user": {"id": 101, "name": "Chesta"}},
        expected_headers={"x-api-version": "1"},
        max_response_time_ms=100,
    )

    failures = validate_response(response, test_case, response_time_ms=150)

    assert failures == [
        "Status code mismatch",
        "Field 'response.user.id' is missing",
        "Field 'response.user.name' value mismatch",
        "Header 'x-api-version' is missing",
        "Response time exceeded the configured limit",
    ]


def test_validate_response_reports_non_json_when_body_is_expected():
    response = httpx.Response(
        200,
        text="not-json",
        request=httpx.Request("GET", "http://example.test/users/101"),
    )
    test_case = SimpleNamespace(
        expected_status_code=200,
        expected_response={"name": "Chesta"},
        expected_headers=None,
        max_response_time_ms=None,
    )

    assert validate_response(response, test_case, response_time_ms=5) == [
        "Response is not valid JSON"
    ]
