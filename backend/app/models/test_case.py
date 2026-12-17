from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    JSON,
    DateTime,
    func
)

from sqlalchemy.orm import relationship

from app.database.base import Base


class TestCase(Base):

    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)

    api_endpoint_id = Column(
        Integer,
        ForeignKey("api_endpoints.id"),
        nullable=False
    )

    name = Column(String(150), nullable=False)

    expected_status_code = Column(Integer, nullable=False)

    expected_response = Column(JSON, nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    # Relationship with APIEndpoint
    api_endpoint = relationship(
        "APIEndpoint",
        back_populates="test_cases"
    )