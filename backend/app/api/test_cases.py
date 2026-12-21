from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.test_case import TestCase
from app.models.api_endpoint import APIEndpoint

from app.schemas.test_case import (
    TestCaseCreate,
    TestCaseResponse
)


router = APIRouter(
    prefix="/test-cases",
    tags=["Test Cases"]
)


# CREATE TEST CASE
@router.post("/", response_model=TestCaseResponse, status_code=201)
def create_test_case(
    test_case_data: TestCaseCreate,
    db: Session = Depends(get_db)
):

    # Check whether the API endpoint exists
    api_endpoint = db.query(APIEndpoint).filter(
        APIEndpoint.id == test_case_data.api_endpoint_id
    ).first()

    if not api_endpoint:
        raise HTTPException(
            status_code=404,
            detail="API endpoint not found"
        )

    # Create test case
    new_test_case = TestCase(
        api_endpoint_id=test_case_data.api_endpoint_id,
        name=test_case_data.name,
        description=test_case_data.description,
        expected_status_code=test_case_data.expected_status_code,
        expected_response=test_case_data.expected_response,
        expected_headers=test_case_data.expected_headers
    )

    db.add(new_test_case)

    db.commit()

    db.refresh(new_test_case)

    return new_test_case


# GET ALL TEST CASES
@router.get("/", response_model=list[TestCaseResponse])
def get_test_cases(
    db: Session = Depends(get_db)
):

    test_cases = db.query(TestCase).all()

    return test_cases


# GET TEST CASE BY ID
@router.get("/{test_case_id}", response_model=TestCaseResponse)
def get_test_case(
    test_case_id: int,
    db: Session = Depends(get_db)
):

    test_case = db.query(TestCase).filter(
        TestCase.id == test_case_id
    ).first()

    if not test_case:
        raise HTTPException(
            status_code=404,
            detail="Test case not found"
        )

    return test_case


# GET TEST CASES FOR ONE API ENDPOINT
@router.get(
    "/by-api/{api_endpoint_id}",
    response_model=list[TestCaseResponse]
)
def get_test_cases_by_api(
    api_endpoint_id: int,
    db: Session = Depends(get_db)
):

    api_endpoint = db.query(APIEndpoint).filter(
        APIEndpoint.id == api_endpoint_id
    ).first()

    if not api_endpoint:
        raise HTTPException(
            status_code=404,
            detail="API endpoint not found"
        )

    test_cases = db.query(TestCase).filter(
        TestCase.api_endpoint_id == api_endpoint_id
    ).all()

    return test_cases