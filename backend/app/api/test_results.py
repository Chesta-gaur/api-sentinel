from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.test_result import TestResult
from app.schemas.test_result import TestResultResponse


router = APIRouter(
    prefix="/test-results",
    tags=["Test Results"],
)


@router.get("/", response_model=list[TestResultResponse])
def get_test_results(db: Session = Depends(get_db)):
    return db.query(TestResult).order_by(TestResult.id.desc()).all()


@router.get("/{result_id}", response_model=TestResultResponse)
def get_test_result(
    result_id: int,
    db: Session = Depends(get_db),
):
    result = db.query(TestResult).filter(TestResult.id == result_id).first()
    if result is None:
        raise HTTPException(status_code=404, detail="Test result not found")
    return result
