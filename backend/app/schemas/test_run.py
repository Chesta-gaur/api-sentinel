from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TestRunResponse(BaseModel):
    id: int
    name: str | None = None
    status: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    started_at: datetime
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
