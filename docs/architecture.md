# Initial architecture and data model

## Request flow

1. A user configures an environment, endpoint, and test case through the FastAPI application.
2. The runner combines the environment base URL with the endpoint path and builds a bounded HTTPX request.
3. The assertion service checks the expected status and configured JSON properties.
4. The service records a test run and its individual result in MySQL through SQLAlchemy.
5. The API returns a concise result; the React dashboard will present the same information later.

The runner is an outbound HTTP client, so target URL validation, timeouts, and secret redaction are core requirements.

## MVP entities

| Entity | Key fields | Relationship / purpose |
|---|---|---|
| Environment | id, name, base_url, created_at | Has endpoints and identifies a target base URL such as local or development. |
| ApiEndpoint | id, environment_id, name, path, method, enabled | Belongs to an environment; stores endpoint details without embedding a full URL in each test. |
| TestCase | id, endpoint_id, name, request_headers, query_params, request_body, expected_status, json_checks, timeout_seconds, enabled | Belongs to an endpoint; holds request inputs and expected response conditions. |
| TestRun | id, environment_id, started_at, finished_at, outcome | One execution event, initially for one or more selected test cases. |
| TestResult | id, run_id, test_case_id, outcome, actual_status, response_time_ms, failure_reason, completed_at | One test case outcome in a run. Never store full sensitive request headers. |

Relationships: Environment 1-to-many ApiEndpoint; ApiEndpoint 1-to-many TestCase; Environment 1-to-many TestRun; TestRun 1-to-many TestResult; TestCase 1-to-many TestResult.

Test suites are deferred until single and multi-test runs work. Do not store secrets as plain text in this MVP; begin with non-secret headers and document secure secret handling as a future extension.

## Initial assertions

- Expected HTTP status code.
- Required JSON property paths and optional expected values.
- Request success within the configured timeout.
- Response duration recorded in milliseconds.

## First milestone acceptance criteria

- Create an endpoint and a test case using the application's API.
- Execute the test against a local demo API.
- Correctly report a passing response and a deliberate failure.
- Persist and retrieve the run/result with status, duration, and failure reason.
- Test assertion behavior without depending on a live third-party service.

