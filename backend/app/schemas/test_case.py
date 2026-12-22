from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TestCaseCreate(BaseModel):

    api_endpoint_id: int

    name: str

    description: str | None = None

    expected_status_code: int

    expected_response: dict | None = None

    expected_headers: dict | None = None

    max_response_time_ms: int | None = None


class TestCaseResponse(BaseModel):

    id: int

    api_endpoint_id: int

    name: str

    description: str | None = None

    expected_status_code: int

    expected_response: dict | None = None

    expected_headers: dict | None = None

    max_response_time_ms: int | None = None

    model_config = ConfigDict(from_attributes=True)

class TestExecutionResponse(BaseModel):

    test_run_id: int


    test_case_id: int

    passed: bool

    expected_status_code: int

    actual_status_code: int | None = None

    response_time_ms: float | None = None

    response_body: Any = None

    error: str | None = None

    failures: list[str] = Field(default_factory=list)
