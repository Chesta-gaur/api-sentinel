# API Sentinel

API Sentinel is a Python-based API monitoring and automated testing platform. It is designed to register API endpoints, configure test cases, run checks against authorized environments, validate responses, and review execution history.

## Project goals

- Register environments and API endpoints.
- Define test cases with request details and expected response conditions.
- Run checks using HTTPX and report pass/fail, response time, and failure reasons.
- Store test runs and results for later review.
- Add a React dashboard after the backend workflow is reliable.

Only run checks against APIs you own or are authorized to test. The runner will use timeouts, validate target URLs, and avoid logging credentials.

## Planned technology stack

- Python, FastAPI, Pydantic
- HTTPX for requests sent by the test runner
- SQLAlchemy with MySQL
- Pytest for testing API Sentinel itself
- React for the dashboard

## Development setup

Requirements: Python 3.11 or newer, Git, and a local MySQL Server for database work.

```powershell
Set-Location -LiteralPath 'D:\chesta_gaur\Projects 2026\api sentinel'
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Set-Location backend
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation. The current health route is `GET /health-check/`.

Keep `backend/.env` local and private. Use `backend/.env.example` for safe placeholders; do not put real passwords or tokens in it.

## Current project structure

```text
api-sentinel/
├── backend/
│   ├── .env                  # Local settings; ignored by Git
│   ├── .env.example          # Safe placeholder settings
│   ├── requirements.txt
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── health.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   └── connection.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── environment.py
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   └── tests/
├── docs/
│   └── architecture.md
├── .gitignore
└── README.md
```

The Day 3 database files currently contain placeholders. The MySQL connection, Environment model, and table creation still need to be implemented and verified. The Day 4 APIEndpoint and TestCase models have not been added yet.

## Progress

- **Day 1 — Complete:** Project scope, architecture, data model, README, and setup files prepared. Day 1 documentation was pushed to GitHub in commit `ff58f5e`.
- **Day 2 — Complete:** FastAPI application and health route created; the app and interactive docs were opened locally.
- **Day 3 — In progress:** MySQL-related project structure and dependency declarations are in place. Still needed: install the MySQL dependencies, set a local `DATABASE_URL`, connect SQLAlchemy to MySQL, create the `environments` table, and verify it in Workbench.
- **Day 4 — Planned:** Add API endpoint and test case models, connect them with foreign keys and ORM relationships, then create and inspect the tables.

## Next milestone

Finish and verify the Day 3 MySQL connection before generating the Day 4 tables.
