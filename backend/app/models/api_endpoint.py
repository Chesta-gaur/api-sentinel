from sqlalchemy import Column, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.database.base import Base


class APIEndpoint(Base):
    __tablename__ = "api_endpoints"

    id = Column(Integer, primary_key=True, index=True)
    environment_id = Column(
        Integer,
        ForeignKey("environments.id"),
        nullable=False,
    )
    name = Column(String(100), nullable=False)
    method = Column(String(10), nullable=False)
    url = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    headers = Column(JSON, nullable=True)
    query_params = Column(JSON, nullable=True)
    request_body = Column(JSON, nullable=True)
    auth_type = Column(
        String(20),
        nullable=False,
        default="none",
        server_default="none",
    )
    auth_config = Column(JSON, nullable=True)

    environment = relationship(
        "Environment",
        back_populates="api_endpoints",
    )
    test_cases = relationship(
        "TestCase",
        back_populates="api_endpoint",
    )
