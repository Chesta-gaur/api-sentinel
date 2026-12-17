from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.environment import Environment

from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentResponse
)


router = APIRouter(
    prefix="/environments",
    tags=["Environments"]
)


# CREATE ENVIRONMENT
@router.post("/", response_model=EnvironmentResponse, status_code=201)
def create_environment(
    environment_data: EnvironmentCreate,
    db: Session = Depends(get_db)
):

    # Check whether environment already exists
    existing_environment = db.query(Environment).filter(
        Environment.name == environment_data.name
    ).first()

    if existing_environment:
        raise HTTPException(
            status_code=409,
            detail="Environment already exists"
        )

    # Create database object
    new_environment = Environment(
        name=environment_data.name,
        base_url=environment_data.base_url,
        description=environment_data.description
    )

    # Save to database
    db.add(new_environment)

    db.commit()

    db.refresh(new_environment)

    return new_environment


# GET ALL ENVIRONMENTS
@router.get("/", response_model=list[EnvironmentResponse])
def get_environments(
    db: Session = Depends(get_db)
):

    environments = db.query(Environment).all()

    return environments


# GET ENVIRONMENT BY ID
@router.get("/{environment_id}", response_model=EnvironmentResponse)
def get_environment(
    environment_id: int,
    db: Session = Depends(get_db)
):

    environment = db.query(Environment).filter(
        Environment.id == environment_id
    ).first()

    if not environment:
        raise HTTPException(
            status_code=404,
            detail="Environment not found"
        )

    return environment