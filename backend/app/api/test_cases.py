from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.api_endpoint import APIEndpoint
from app.models.environment import Environment
from app.models.test_case import TestCase
from app.schemas.test_case import TestCaseCreate, TestCaseResponse, TestExecutionResponse
from app.services.test_run_service import execute_test_cases


router = APIRouter(
    prefix="/test-cases",
    tags=["Test Cases"],
)


@router.post("/", response_model=TestCaseResponse, status_code=201)
def create_test_case(
    test_case_data: TestCaseCreate,
    db: Session = Depends(get_db),
):
    api_endpoint = (
        db.query(APIEndpoint)
        .filter(APIEndpoint.id == test_case_data.api_endpoint_id)
        .first()
    )
    if api_endpoint is None:
        raise HTTPException(status_code=404, detail="API endpoint not found")

    new_test_case = TestCase(
        api_endpoint_id=test_case_data.api_endpoint_id,
        name=test_case_data.name,
        description=test_case_data.description,
        expected_status_code=test_case_data.expected_status_code,
        expected_response=test_case_data.expected_response,
        expected_headers=test_case_data.expected_headers,
        max_response_time_ms=test_case_data.max_response_time_ms,
    )
    db.add(new_test_case)
    db.commit()
    db.refresh(new_test_case)
    return new_test_case


@router.get("/", response_model=list[TestCaseResponse])
def get_test_cases(db: Session = Depends(get_db)):
    return db.query(TestCase).all()


@router.get(
    "/by-api/{api_endpoint_id}",
    response_model=list[TestCaseResponse],
)
def get_test_cases_by_api(
    api_endpoint_id: int,
    db: Session = Depends(get_db),
):
    api_endpoint = (
        db.query(APIEndpoint)
        .filter(APIEndpoint.id == api_endpoint_id)
        .first()
    )
    if api_endpoint is None:
        raise HTTPException(status_code=404, detail="API endpoint not found")
    return (
        db.query(TestCase)
        .filter(TestCase.api_endpoint_id == api_endpoint_id)
        .all()
    )


@router.post(
    "/{test_case_id}/execute",
    response_model=TestExecutionResponse,
)
def run_test_case(
    test_case_id: int,
    db: Session = Depends(get_db),
):
    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")

    run, executions = execute_test_cases(
        db,
        [test_case],
        name=f"{test_case.name} run",
    )
    return executions[0]


@router.get("/{test_case_id}", response_model=TestCaseResponse)
def get_test_case(
    test_case_id: int,
    db: Session = Depends(get_db),
):
    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    return test_case
