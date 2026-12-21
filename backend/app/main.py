from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.environments import router as environment_router
from app.api.api_endpoints import router as api_endpoint_router
from app.api.test_cases import router as test_case_router


app = FastAPI(
    title="API Sentinel",
    description="API Monitoring and Automated Testing Framework.",
    version="1.0.0",
)


@app.get("/")
def root():

    return {
        "message": "Welcome to API Sentinel",
        "status": "running"
    }


app.include_router(health_router)

app.include_router(environment_router)

app.include_router(api_endpoint_router)

app.include_router(test_case_router)