from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(
        Integer,
        ForeignKey("test_runs.id"),
        nullable=False,
    )
    test_case_id = Column(
        Integer,
        ForeignKey("test_cases.id"),
        nullable=False,
    )
    status = Column(String(20), nullable=False)
    expected_status_code = Column(Integer, nullable=False)
    actual_status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Float, nullable=True)
    response_body = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    executed_at = Column(DateTime, nullable=False, server_default=func.now())

    test_run = relationship("TestRun", back_populates="results")
    test_case = relationship("TestCase", back_populates="results")
