from sqlalchemy import func
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.api_endpoint import APIEndpoint
from app.models.test_case import TestCase
from app.models.test_result import TestResult
from app.models.test_run import TestRun

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    total_apis = db.query(func.count(APIEndpoint.id)).scalar() or 0
    total_test_cases = db.query(func.count(TestCase.id)).scalar() or 0
    total_runs = db.query(func.count(TestRun.id)).scalar() or 0
    total_passed = db.query(func.coalesce(func.sum(TestRun.passed_tests), 0)).scalar() or 0
    total_failed = db.query(func.coalesce(func.sum(TestRun.failed_tests), 0)).scalar() or 0
    tested = total_passed + total_failed
    return {
        "total_apis": total_apis,
        "total_test_cases": total_test_cases,
        "total_runs": total_runs,
        "total_passed": total_passed,
        "total_failed": total_failed,
        "pass_percentage": round(total_passed * 100 / tested, 2) if tested else 0.0,
    }


@router.get("/recent-runs")
def get_recent_runs(limit: int = 10, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))
    runs = db.query(TestRun).order_by(TestRun.started_at.desc(), TestRun.id.desc()).limit(limit).all()
    return [
        {
            "id": run.id,
            "name": run.name,
            "status": run.status,
            "total_tests": run.total_tests,
            "passed_tests": run.passed_tests,
            "failed_tests": run.failed_tests,
            "started_at": run.started_at,
            "completed_at": run.completed_at,
        }
        for run in runs
    ]


@router.get("/pass-fail-summary")
def get_pass_fail_summary(db: Session = Depends(get_db)):
    passed, failed = db.query(
        func.coalesce(func.sum(TestRun.passed_tests), 0),
        func.coalesce(func.sum(TestRun.failed_tests), 0),
    ).one()
    return {"passed": int(passed or 0), "failed": int(failed or 0)}


@router.get("/response-time-summary")
def get_response_time_summary(db: Session = Depends(get_db)):
    average, minimum, maximum = db.query(
        func.avg(TestResult.response_time_ms),
        func.min(TestResult.response_time_ms),
        func.max(TestResult.response_time_ms),
    ).filter(TestResult.response_time_ms.is_not(None)).one()
    recent = (
        db.query(TestResult.response_time_ms)
        .filter(TestResult.response_time_ms.is_not(None))
        .order_by(TestResult.id.desc())
        .limit(20)
        .all()
    )
    return {
        "average_ms": round(float(average), 2) if average is not None else None,
        "minimum_ms": float(minimum) if minimum is not None else None,
        "maximum_ms": float(maximum) if maximum is not None else None,
        "recent_response_times_ms": [float(row[0]) for row in reversed(recent)],
    }
