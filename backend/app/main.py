from fastapi import FastAPI
from app.api.health import router as health_router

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