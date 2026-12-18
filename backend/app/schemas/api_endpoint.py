from pydantic import BaseModel, ConfigDict
from typing import Literal


class APIEndpointCreate(BaseModel):

    environment_id: int

    name: str

    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]

    url: str

    description: str | None = None


class APIEndpointResponse(BaseModel):

    id: int

    environment_id: int

    name: str

    method: str

    url: str

    description: str | None = None

    model_config = ConfigDict(from_attributes=True)