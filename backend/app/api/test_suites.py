from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.test_case import TestCase
from app.models.test_suite import TestSuite
from app.schemas.test_suite import (
    TestSuiteCreate,
    TestSuiteExecutionResponse,
    TestSuiteResponse,
)
from app.services.test_run_service import execute_test_cases


router = APIRouter(
    prefix="/test-suites",
    tags=["Test Suites"],
)


def _suite_response(suite):
    return {
        "id": suite.id,
        "name": suite.name,
        "description": suite.description,
        "created_at": suite.created_at,
        "test_case_ids": [test_case.id for test_case in suite.test_cases],
    }


@router.post("/", response_model=TestSuiteResponse, status_code=201)
def create_test_suite(
    suite_data: TestSuiteCreate,
    db: Session = Depends(get_db),
):
    existing = db.query(TestSuite).filter(TestSuite.name == suite_data.name).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Test suite already exists")

    suite = TestSuite(name=suite_data.name, description=suite_data.description)
    db.add(suite)
    db.commit()
    db.refresh(suite)
    return _suite_response(suite)


@router.get("/", response_model=list[TestSuiteResponse])
def get_test_suites(db: Session = Depends(get_db)):
    return [_suite_response(suite) for suite in db.query(TestSuite).all()]


@router.get("/{suite_id}", response_model=TestSuiteResponse)
def get_test_suite(suite_id: int, db: Session = Depends(get_db)):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")
    return _suite_response(suite)


@router.put("/{suite_id}", response_model=TestSuiteResponse)
def update_test_suite(
    suite_id: int,
    suite_data: TestSuiteCreate,
    db: Session = Depends(get_db),
):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")

    duplicate = (
        db.query(TestSuite)
        .filter(TestSuite.name == suite_data.name, TestSuite.id != suite_id)
        .first()
    )
    if duplicate is not None:
        raise HTTPException(status_code=409, detail="Test suite already exists")

    suite.name = suite_data.name
    suite.description = suite_data.description
    db.commit()
    db.refresh(suite)
    return _suite_response(suite)


@router.delete("/{suite_id}", status_code=204)
def delete_test_suite(suite_id: int, db: Session = Depends(get_db)):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")
    suite.test_cases.clear()
    db.delete(suite)
    db.commit()
    return None


@router.post(
    "/{suite_id}/test-cases/{test_case_id}",
    response_model=TestSuiteResponse,
)
def add_test_case_to_suite(
    suite_id: int,
    test_case_id: int,
    db: Session = Depends(get_db),
):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")

    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")

    if test_case not in suite.test_cases:
        suite.test_cases.append(test_case)
        db.commit()
        db.refresh(suite)
    return _suite_response(suite)


@router.delete(
    "/{suite_id}/test-cases/{test_case_id}",
    response_model=TestSuiteResponse,
)
def remove_test_case_from_suite(
    suite_id: int,
    test_case_id: int,
    db: Session = Depends(get_db),
):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")

    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")

    if test_case not in suite.test_cases:
        raise HTTPException(status_code=404, detail="Test case is not in this suite")

    suite.test_cases.remove(test_case)
    db.commit()
    db.refresh(suite)
    return _suite_response(suite)


@router.post(
    "/{suite_id}/execute",
    response_model=TestSuiteExecutionResponse,
)
def execute_test_suite(suite_id: int, db: Session = Depends(get_db)):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if suite is None:
        raise HTTPException(status_code=404, detail="Test suite not found")
    if not suite.test_cases:
        raise HTTPException(status_code=400, detail="Cannot execute an empty test suite")

    run, results = execute_test_cases(db, list(suite.test_cases), suite.name)
    return {
        "test_run_id": run.id,
        "suite_id": suite.id,
        "status": run.status,
        "total_tests": run.total_tests,
        "passed_tests": run.passed_tests,
        "failed_tests": run.failed_tests,
        "results": results,
    }
