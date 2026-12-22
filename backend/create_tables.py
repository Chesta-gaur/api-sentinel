from app.database.base import Base
from app.database.connection import engine

# Register all models
from app.models import Environment, APIEndpoint, TestCase, TestRun, TestResult, TestSuite

Base.metadata.create_all(bind=engine)

print("All database tables created successfully!")
