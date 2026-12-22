import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models import APIEndpoint, Environment


@pytest.fixture
def api_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    with testing_session() as db:
        environment = Environment(name="Test Local", base_url="http://localhost:8000")
        db.add(environment)
        db.flush()
        endpoint = APIEndpoint(
            environment_id=environment.id,
            name="Get Demo User",
            method="GET",
            url="/users/101",
        )
        db.add(endpoint)
        db.commit()
        endpoint_id = endpoint.id

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, endpoint_id
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()
