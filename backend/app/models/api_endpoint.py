from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database.base import Base


class APIEndpoint(Base):

    __tablename__ = "api_endpoints"

    id = Column(Integer, primary_key=True, index=True)

    environment_id = Column(
        Integer,
        ForeignKey("environments.id"),
        nullable=False
    )

    name = Column(String(100), nullable=False)

    method = Column(String(10), nullable=False)

    url = Column(String(500), nullable=False)

    description = Column(Text, nullable=True)

    # Relationship with Environment
    environment = relationship(
        "Environment",
        back_populates="api_endpoints"
    )

    # Relationship with TestCase
    test_cases = relationship(
        "TestCase",
        back_populates="api_endpoint"
    )