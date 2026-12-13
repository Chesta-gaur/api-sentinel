# API Sentinel

An application where a developer can register API endpoints, configure test cases, execute checks across environments, validate responses, and review detailed execution reports.

## First release goals

- Register environments and API endpoints.
- Configure test cases with an HTTP method, request data, expected status, and basic JSON checks.
- Run a test with HTTPX and report pass/fail, response time, and a useful failure reason.
- Store executions and results so previous runs can be reviewed.
- Provide a small dashboard after the backend workflow is reliable.

The first release is for local and explicitly authorized test APIs. It is not a general-purpose API client or production load-testing tool.

## Planned stack

- Python, FastAPI, Pydantic
- HTTPX for requests made by the test runner
- SQLAlchemy with SQLite for the first local version
- Pytest for tests of API Sentinel itself
- React for the later dashboard

## Development setup

Requirements: Python 3.11 or newer and Git.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

The app entry point will be added during the backend foundation milestone.

## Project layout

```text
backend/
  app/
    api/          HTTP routes
    core/         configuration and shared concerns
    database/     database setup
    models/       SQLAlchemy entities
    schemas/      request and response validation
    services/     test execution and assertion logic
    main.py       FastAPI application
  tests/          tests for API Sentinel
docs/
  architecture.md
```

## Safety

Only run checks against APIs you own or have permission to test. The runner will use request timeouts, validate target URLs, and avoid writing credentials or authorization headers to logs.

## Status

Day 1: scope, initial architecture, and data model drafted. Backend implementation is next.
