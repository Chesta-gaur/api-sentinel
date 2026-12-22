from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TestSuiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None


class TestSuiteResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    created_at: datetime
    test_case_ids: list[int]

    model_config = ConfigDict(from_attributes=True)


class TestSuiteExecutionResponse(BaseModel):
    test_run_id: int
    suite_id: int
    status: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    results: list[dict]
