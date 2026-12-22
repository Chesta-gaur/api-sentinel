from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, Text, func
from sqlalchemy.orm import relationship

from app.database.base import Base


test_suite_cases = Table(
    "test_suite_cases",
    Base.metadata,
    Column(
        "test_suite_id",
        Integer,
        ForeignKey("test_suites.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "test_case_id",
        Integer,
        ForeignKey("test_cases.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class TestSuite(Base):
    __tablename__ = "test_suites"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    test_cases = relationship(
        "TestCase",
        secondary=test_suite_cases,
        back_populates="test_suites",
    )
