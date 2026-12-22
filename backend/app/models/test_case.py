from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    api_endpoint_id = Column(
        Integer,
        ForeignKey("api_endpoints.id"),
        nullable=False,
    )
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    expected_status_code = Column(Integer, nullable=False)
    expected_response = Column(JSON, nullable=True)
    expected_headers = Column(JSON, nullable=True)
    max_response_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    results = relationship("TestResult", back_populates="test_case")
    test_suites = relationship(
        "TestSuite",
        secondary="test_suite_cases",
        back_populates="test_cases",
    )

    api_endpoint = relationship(
        "APIEndpoint",
        back_populates="test_cases",
    )
