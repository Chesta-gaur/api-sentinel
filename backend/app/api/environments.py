from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.environment import Environment
from app.schemas.environment import EnvironmentCreate, EnvironmentResponse

router = APIRouter(prefix="/environments", tags=["Environments"])


@router.post("/", response_model=EnvironmentResponse, status_code=201)
def create_environment(environment_data: EnvironmentCreate, db: Session = Depends(get_db)):
    existing = db.query(Environment).filter(Environment.name == environment_data.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Environment already exists")
    environment = Environment(
        name=environment_data.name,
        base_url=environment_data.base_url,
        description=environment_data.description,
        allowed_hosts=environment_data.allowed_hosts,
        enabled=environment_data.enabled,
    )
    db.add(environment)
    db.commit()
    db.refresh(environment)
    return environment


@router.get("/", response_model=list[EnvironmentResponse])
def get_environments(db: Session = Depends(get_db)):
    return db.query(Environment).all()


@router.get("/{environment_id}", response_model=EnvironmentResponse)
def get_environment(environment_id: int, db: Session = Depends(get_db)):
    environment = db.query(Environment).filter(Environment.id == environment_id).first()
    if not environment:
        raise HTTPException(status_code=404, detail="Environment not found")
    return environment
