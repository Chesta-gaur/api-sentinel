from pydantic import BaseModel, ConfigDict


class TestCaseCreate(BaseModel):

    api_endpoint_id: int

    name: str

    description: str | None = None

    expected_status_code: int

    expected_response: dict | None = None

    expected_headers: dict | None = None


class TestCaseResponse(BaseModel):

    id: int

    api_endpoint_id: int

    name: str

    description: str | None = None

    expected_status_code: int

    expected_response: dict | None = None

    expected_headers: dict | None = None

    model_config = ConfigDict(from_attributes=True)