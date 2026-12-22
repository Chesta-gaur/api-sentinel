from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class TestResultResponse(BaseModel):
    id: int
    test_run_id: int
    test_case_id: int
    status: str
    expected_status_code: int
    actual_status_code: int | None = None
    response_time_ms: float | None = None
    response_body: Any = None
    error_message: str | None = None
    executed_at: datetime

    model_config = ConfigDict(from_attributes=True)
