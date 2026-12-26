# API Sentinel

API Sentinel is a portfolio project for API testing and monitoring. It lets a user register environments and endpoints, define checks, execute individual checks or suites, and inspect saved run history through a FastAPI backend and React dashboard.

## Project goals

This project demonstrates REST API design, database modeling, outbound HTTP requests, response assertions, test automation, frontend integration, and containerization. The intended portfolio outcome is a usable workflow that can register an authorized API, define checks, execute them, show pass/fail explanations, and retain run history.

Only run checks against services you own or are authorized to test. API Sentinel requires explicit environment records and hostname allowlists, limits plain HTTP to localhost, disables redirects, uses a request timeout, and keeps authentication values in environment variables. The runner resolves a configured hostname and rejects non-public addresses except localhost. DNS is resolved again by the HTTP client, so network-level egress controls are still needed to fully protect against DNS rebinding. Response streaming size limits and production deployment hardening remain future security work.

## Features implemented

- Environment registration with enabled state and allowed hostname configuration.
- API endpoint registration with method, relative path, headers, query parameters, request body, and bearer/basic/API-key configuration.
- Test cases with expected HTTP status, JSON subset, response headers, and optional response-time threshold.
- Individual and suite execution through HTTPX with saved test runs and per-case results.
- Dashboard summary, pass/fail totals, recent runs, and response-time analytics.
- React screens for overview, environments, endpoints, test cases, suites, history, and reports.
- Automated backend tests using an isolated in-memory SQLite database and mocked target requests.
- Docker Compose files for backend, frontend, and a persistent MySQL service.

## Technology

- Python 3.11+, FastAPI, Pydantic, SQLAlchemy, MySQL, PyMySQL
- HTTPX for target API requests
- Pytest for backend tests
- React, Vite, Axios, React Router, Recharts
- Docker and Docker Compose configuration

## Architecture

```text
React browser app (Vite / Nginx)
          │ Axios + HTTP / JSON
          ▼
FastAPI REST API ── HTTPX ──► allowlisted target API
          │
          ▼
SQLAlchemy ── MySQL
   environments, api_endpoints, test_cases,
   test_suites, test_runs, test_results
```

HTTPX executes the APIs registered in API Sentinel. Pytest exercises API Sentinel’s own routes and services using a temporary test database and mocked HTTPX calls.

## Project structure

```text
api-sentinel/
├── backend/
│   ├── __init__.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── api_endpoints.py
│   │   │   ├── dashboard.py
│   │   │   ├── environments.py
│   │   │   ├── health.py
│   │   │   ├── test_cases.py
│   │   │   ├── test_results.py
│   │   │   ├── test_runs.py
│   │   │   └── test_suites.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── connection.py
│   │   │   └── session.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── api_endpoint.py
│   │   │   ├── environment.py
│   │   │   ├── test_case.py
│   │   │   ├── test_result.py
│   │   │   ├── test_run.py
│   │   │   └── test_suite.py
│   │   ├── schemas/
│   │   │   ├── api_endpoint.py
│   │   │   ├── environment.py
│   │   │   ├── test_case.py
│   │   │   ├── test_result.py
│   │   │   ├── test_run.py
│   │   │   └── test_suite.py
│   │   ├── services/
│   │   │   ├── assertion_service.py
│   │   │   ├── execution_service.py
│   │   │   └── test_run_service.py
│   │   └── main.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_assertions.py
│   │   ├── test_environment_dashboard.py
│   │   ├── test_execution_config.py
│   │   ├── test_test_cases.py
│   │   └── test_test_suites.py
│   ├── .dockerignore
│   ├── .env.example
│   ├── Dockerfile
│   ├── create_tables.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/client.js
│   │   ├── components/ui.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Endpoints.jsx
│   │   │   ├── Environments.jsx
│   │   │   ├── History.jsx
│   │   │   ├── Reports.jsx
│   │   │   ├── Suites.jsx
│   │   │   └── TestCases.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .dockerignore
│   ├── .env.example
│   ├── Dockerfile
│   ├── index.html
│   ├── nginx.conf
│   ├── package.json
│   ├── pnpm-lock.yaml
│   └── vite.config.js
├── docs/architecture.md
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Local setup

### Backend

From the project root in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Set-Location backend
```

Configure `backend/.env` using `backend/.env.example` as a reference. Keep real credentials private. Create missing tables in the configured MySQL database:

```powershell
python create_tables.py
```

Start the backend from `backend`:

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; OpenAPI docs are at `http://127.0.0.1:8000/docs`. Health check: `GET /health-check/`.

### Frontend

Install Node.js with npm, then install the pinned pnpm version with `npm install -g pnpm@11.25.0`. From the project root:

```powershell
Copy-Item frontend\.env.example frontend\.env
Set-Location frontend
pnpm install --frozen-lockfile
pnpm dev
```

The frontend reads `VITE_API_BASE_URL` from `frontend/.env`; its safe local default is `http://127.0.0.1:8000`. Vite’s current guide requires Node.js 20.19+ or 22.12+; use a supported Node version. [Vite guide](https://vite.dev/guide/)

### Docker Compose

Copy `.env.example` to `.env`, replace both placeholder passwords with local values, then run from the project root:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The Compose file exposes the backend on port 8000 and the frontend on port 5173. MySQL data persists in the `mysql_data` volume. The backend container runs `create_tables.py` at startup; SQLAlchemy creates missing tables only. Existing column changes still require a migration.

## API areas

| Prefix | Purpose |
| --- | --- |
| `/health-check/` | API process health |
| `/environments/` | Register and list environments |
| `/api-endpoints/` | Register and list API endpoint definitions |
| `/test-cases/` | Create/list cases and execute one with `POST /test-cases/{id}/execute` |
| `/test-suites/` | Manage suites and membership; execute with `POST /test-suites/{id}/execute` |
| `/test-runs/` | Retrieve execution history and run results |
| `/test-results/` | Retrieve individual saved results |
| `/dashboard/summary` | Counts and pass percentage |
| `/dashboard/recent-runs` | Recent execution history |
| `/dashboard/pass-fail-summary` | Aggregate pass/fail counts |
| `/dashboard/response-time-summary` | Average/minimum/maximum and recent response timings |

See `/docs` for exact request and response schemas.

## Database design

- One environment has many API endpoints.
- One API endpoint has many test cases.
- Test suites and test cases have a many-to-many relationship through `test_suite_cases`.
- A test run stores aggregate counts and timestamps.
- A test result records one test case’s status, expected/actual status, timing, sanitized response body, and failure reason.

`create_tables.py` calls SQLAlchemy `Base.metadata.create_all()`: it creates missing tables but does not migrate changed columns on existing tables. The development schema changes so far were applied additively. Alembic migrations remain a useful next improvement.

## Testing

Run from `backend`:

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests
```

Current result: **25 passed**. The suite uses temporary in-memory SQLite and mocks outbound target requests, so it does not create example MySQL rows or contact external APIs. One Starlette deprecation warning about its HTTPX TestClient integration remains; it does not fail the tests.

## Milestone status

- **Days 1–12 — Complete:** Project foundation, FastAPI, MySQL models, CRUD APIs, execution, assertions, authentication configuration, result history, and test suites.
- **Days 13–14 — Complete:** Environment enablement/host allowlists and dashboard reporting APIs.
- **Day 15 — Complete:** Isolated Pytest coverage for core API flows, execution, assertions, suites, environments, and reports.
- **Days 16–20 — Implemented and production build verified:** React screens are wired to backend endpoints; dependencies are pinned in `frontend/pnpm-lock.yaml`, and `pnpm build` completed successfully. Browser-to-MySQL end-to-end flows still need a live runtime check.
- **Day 21 — Partial:** Backend/frontend route wiring and local CORS are present; full browser-to-MySQL end-to-end scenarios still need to be run with both services running.
- **Day 22 — Configuration written, validation pending:** Dockerfiles, Compose health checks, persistent MySQL volume, and README are in place. Docker is not available in the current tool environment, so container builds have not been run.

## Next steps

1. Start both local services and verify that environment, endpoint, case, execution, suite, history, and report workflows work together in a browser.
2. Launch backend and frontend; exercise create, execute, and history flows in the browser.
3. Test Docker Compose on a machine with Docker and verify database, backend, and frontend health.
4. Add streaming response-size limits and network-level egress controls for stronger SSRF protection.
5. Add Alembic migrations and capture real application screenshots for the portfolio.

## Resume description

Use only after the frontend and Docker steps above have been verified:

> Built API Sentinel, an API testing and monitoring platform using FastAPI, HTTPX, SQLAlchemy, MySQL, React, and Pytest. Implemented environment and endpoint management, configurable API checks, response assertions, test suite execution, saved run history, and dashboard reporting.
