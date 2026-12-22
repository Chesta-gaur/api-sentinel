from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.environments import router as environment_router
from app.api.api_endpoints import router as api_endpoint_router
from app.api.test_cases import router as test_case_router
from app.api.test_runs import router as test_runs_router
from app.api.test_results import router as test_results_router
from app.api.test_suites import router as test_suites_router
from app.api.dashboard import router as dashboard_router

app = FastAPI(
    title="API Sentinel",
    description="API Monitoring and Automated Testing Framework.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {"message": "Welcome to API Sentinel", "status": "running"}


app.include_router(health_router)
app.include_router(environment_router)
app.include_router(api_endpoint_router)
app.include_router(test_case_router)
app.include_router(test_runs_router)
app.include_router(test_results_router)
app.include_router(test_suites_router)
app.include_router(dashboard_router)
