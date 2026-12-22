from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.api_endpoint import APIEndpoint
from app.models.environment import Environment

from app.schemas.api_endpoint import (
    APIEndpointCreate,
    APIEndpointResponse
)


router = APIRouter(
    prefix="/api-endpoints",
    tags=["API Endpoints"]
)


# CREATE API ENDPOINT
@router.post("/", response_model=APIEndpointResponse, status_code=201)
def create_api_endpoint(
    endpoint_data: APIEndpointCreate,
    db: Session = Depends(get_db)
):

    # Check whether the environment exists
    environment = db.query(Environment).filter(
        Environment.id == endpoint_data.environment_id
    ).first()

    if not environment:
        raise HTTPException(
            status_code=404,
            detail="Environment not found"
        )

    # Create new API endpoint
    new_endpoint = APIEndpoint(
        environment_id=endpoint_data.environment_id,
        name=endpoint_data.name,
        method=endpoint_data.method,
        url=endpoint_data.url,
        description=endpoint_data.description,
        headers=endpoint_data.headers,
        query_params=endpoint_data.query_params,
        request_body=endpoint_data.request_body,
        auth_type=endpoint_data.auth_type,
        auth_config=endpoint_data.auth_config
    )

    # Save to database
    db.add(new_endpoint)

    db.commit()

    db.refresh(new_endpoint)

    return new_endpoint


# GET ALL API ENDPOINTS
@router.get("/", response_model=list[APIEndpointResponse])
def get_api_endpoints(
    db: Session = Depends(get_db)
):

    endpoints = db.query(APIEndpoint).all()

    return endpoints


# GET API ENDPOINT BY ID
@router.get("/{endpoint_id}", response_model=APIEndpointResponse)
def get_api_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db)
):

    endpoint = db.query(APIEndpoint).filter(
        APIEndpoint.id == endpoint_id
    ).first()

    if not endpoint:
        raise HTTPException(
            status_code=404,
            detail="API endpoint not found"
        )

    return endpoint
