# Current API Sentinel architecture

## Request flow

1. React sends JSON requests to the FastAPI routes through the shared Axios client.
2. FastAPI validates request and response data with Pydantic schemas and uses a SQLAlchemy session for database work.
3. For an execution request, the test-run service loads the case, endpoint, and environment.
4. The execution service validates that the environment is enabled and that its configured hostname is in the environment allowlist. It then builds the request, resolves configured authentication secrets from process environment variables, and calls the target with HTTPX.
5. The assertion service compares the HTTP status, selected expected JSON values, headers, and optional response-time limit.
6. The test-run service commits one TestRun and one TestResult per executed case in a database transaction.
7. React displays the response and dashboard statistics; history and report routes read the persisted records.

## Main relationships

| Relationship | Meaning |
| --- | --- |
| Environment 1-to-many APIEndpoint | A target environment may expose multiple registered API paths. |
| APIEndpoint 1-to-many TestCase | One request definition can have multiple expected scenarios. |
| TestSuite many-to-many TestCase | `test_suite_cases` stores which cases belong to each suite. |
| TestRun 1-to-many TestResult | A run has one saved result for every case it executes. |
| TestCase 1-to-many TestResult | A case can have results in many historical runs. |

## Main tables

- `environments`: base URL, allowed hostnames, enabled state, and description.
- `api_endpoints`: environment foreign key, HTTP method, relative path, request configuration, and authentication references.
- `test_cases`: endpoint foreign key and response expectations.
- `test_suites`: name and description.
- `test_suite_cases`: many-to-many suite/case membership.
- `test_runs`: name, status, counts, and start/completion timestamps.
- `test_results`: case/run foreign keys, pass/fail status, expected/actual status codes, response time, sanitized JSON response, and failure detail.

## Security boundaries and known gaps

- Test execution uses an explicitly registered environment and exact hostname allowlist.
- Plain HTTP is limited to localhost; redirects are disabled and requests have a timeout.
- The runner resolves the configured hostname and rejects non-public IP addresses except local loopback. The HTTP client resolves the hostname again, so DNS rebinding needs network-level egress restrictions for full protection.
- Common secret-looking response fields are redacted before returning or persisting result data. Credentials are referenced by environment-variable names.
- Response downloads are not yet streamed with a maximum byte limit. Add this before using the runner with untrusted or large-response targets.
- `Base.metadata.create_all()` creates missing tables but does not migrate existing table columns. Alembic is a planned improvement.

## Testing approach

Pytest tests API Sentinel using FastAPI TestClient, an isolated in-memory SQLite database, and mocked HTTPX target requests. Tests therefore do not depend on live external APIs or the configured MySQL database.
