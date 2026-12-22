from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.test_run import TestRun
from app.models.test_result import TestResult
from app.schemas.test_result import TestResultResponse
from app.schemas.test_run import TestRunResponse


router = APIRouter(
    prefix="/test-runs",
    tags=["Test Runs"],
)


@router.get("/", response_model=list[TestRunResponse])
def get_test_runs(db: Session = Depends(get_db)):
    return db.query(TestRun).order_by(TestRun.id.desc()).all()


@router.get("/{run_id}/results", response_model=list[TestResultResponse])
def get_test_run_results(
    run_id: int,
    db: Session = Depends(get_db),
):
    test_run = db.query(TestRun).filter(TestRun.id == run_id).first()
    if test_run is None:
        raise HTTPException(status_code=404, detail="Test run not found")

    return (
        db.query(TestResult)
        .filter(TestResult.test_run_id == run_id)
        .order_by(TestResult.id)
        .all()
    )


@router.get("/{run_id}", response_model=TestRunResponse)
def get_test_run(
    run_id: int,
    db: Session = Depends(get_db),
):
    test_run = db.query(TestRun).filter(TestRun.id == run_id).first()
    if test_run is None:
        raise HTTPException(status_code=404, detail="Test run not found")
    return test_run
