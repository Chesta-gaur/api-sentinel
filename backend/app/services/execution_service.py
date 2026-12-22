import ipaddress
import os
import socket
from time import perf_counter
from urllib.parse import urlsplit

import httpx

from app.services.assertion_service import validate_response


_SECRET_HEADER_PARTS = ("authorization", "cookie", "token", "secret", "apikey")


def _failure(test_case, message, response_time_ms=None):
    return {
        "test_run_id": 0,
        "test_case_id": test_case.id,
        "passed": False,
        "expected_status_code": test_case.expected_status_code,
        "actual_status_code": None,
        "response_time_ms": response_time_ms,
        "response_body": None,
        "error": message,
        "failures": [message],
    }


def _build_auth(api_endpoint, headers):
    auth_type = api_endpoint.auth_type or "none"
    config = api_endpoint.auth_config or {}
    if auth_type == "none":
        return None
    if auth_type == "bearer":
        token = os.getenv(config.get("token_env", ""))
        if not token:
            raise ValueError("Bearer token environment variable is not set")
        headers["Authorization"] = f"Bearer {token}"
        return None
    if auth_type == "basic":
        password = os.getenv(config.get("password_env", ""))
        username = config.get("username")
        if not username or not password:
            raise ValueError("Basic authentication environment variable is not set")
        return username, password
    if auth_type == "api_key":
        value = os.getenv(config.get("value_env", ""))
        header_name = config.get("header_name")
        if not header_name or not value:
            raise ValueError("API key environment variable is not set")
        headers[header_name] = value
        return None
    raise ValueError("Unsupported authentication type")


def _validate_target(environment, endpoint_path):
    base_url = environment.base_url.rstrip("/")
    base = urlsplit(base_url)
    path = urlsplit(endpoint_path)
    if (
        base.scheme not in {"http", "https"}
        or not base.hostname
        or base.username is not None
        or base.password is not None
    ):
        return None, "Invalid environment base URL"
    if not getattr(environment, "enabled", True):
        return None, "Environment is disabled"
    if (
        not endpoint_path.startswith("/")
        or endpoint_path.startswith("//")
        or path.scheme
        or path.netloc
        or "\\" in endpoint_path
    ):
        return None, "Invalid endpoint path"

    host = base.hostname.rstrip(".").lower()
    allowed_hosts = {
        item.rstrip(".").lower()
        for item in (getattr(environment, "allowed_hosts", None) or [host])
    }
    if host not in allowed_hosts:
        return None, "Environment hostname is not allowlisted"
    if base.scheme == "http":
        try:
            allowed_http = ipaddress.ip_address(host).is_loopback
        except ValueError:
            allowed_http = host == "localhost"
        if not allowed_http:
            return None, "HTTP is allowed only for localhost development targets"

    # Resolve and reject private, loopback, link-local, reserved, and metadata ranges
    # for non-loopback names. Network egress policy is still needed to prevent DNS rebinding.
    try:
        addresses = {ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host, base.port or (443 if base.scheme == "https" else 80), type=socket.SOCK_STREAM)}
    except (OSError, ValueError):
        return None, "Environment hostname could not be resolved"
    local_target = host == "localhost" or (len(addresses) > 0 and all(ip.is_loopback for ip in addresses))
    if not addresses or any(not ip.is_global for ip in addresses) and not local_target:
        return None, "Environment resolves to a prohibited network address"
    if local_target and any(not ip.is_loopback for ip in addresses):
        return None, "Environment hostname resolves to mixed local and non-local addresses"
    return f"{base_url}{endpoint_path}", None


def execute_api_test(api_endpoint, environment, test_case):
    full_url, target_error = _validate_target(environment, api_endpoint.url)
    if target_error:
        return _failure(test_case, target_error)

    headers = dict(api_endpoint.headers or {})
    for key in headers:
        normalized_key = "".join(character for character in key.lower() if character.isalnum())
        if any(part in normalized_key for part in _SECRET_HEADER_PARTS):
            return _failure(test_case, "Sensitive request headers must use environment-based authentication")
    try:
        auth = _build_auth(api_endpoint, headers)
    except ValueError as error:
        return _failure(test_case, str(error))

    start_time = perf_counter()
    try:
        response = httpx.request(
            method=api_endpoint.method,
            url=full_url,
            headers=headers or None,
            params=api_endpoint.query_params or None,
            json=api_endpoint.request_body,
            auth=auth,
            timeout=10.0,
            follow_redirects=False,
        )
    except httpx.HTTPError as error:
        response_time_ms = (perf_counter() - start_time) * 1000
        return _failure(test_case, f"Request failed: {type(error).__name__}", response_time_ms)

    response_time_ms = (perf_counter() - start_time) * 1000
    try:
        response_body = response.json()
    except ValueError:
        response_body = None
    failures = validate_response(response, test_case, response_time_ms)
    return {
        "test_run_id": 0,
        "test_case_id": test_case.id,
        "passed": not failures,
        "expected_status_code": test_case.expected_status_code,
        "actual_status_code": response.status_code,
        "response_time_ms": response_time_ms,
        "response_body": redact_response_body(response_body),
        "error": None,
        "failures": failures,
    }


def redact_response_body(value):
    sensitive_key_parts = ("authorization", "cookie", "password", "secret", "token", "apikey")
    if isinstance(value, dict):
        redacted = {}
        for key, item in value.items():
            normalized_key = "".join(character for character in str(key).lower() if character.isalnum())
            redacted[key] = "[REDACTED]" if any(part in normalized_key for part in sensitive_key_parts) else redact_response_body(item)
        return redacted
    if isinstance(value, list):
        return [redact_response_body(item) for item in value]
    return value
