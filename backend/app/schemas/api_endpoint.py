import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


_SECRET_HEADER_PARTS = ("authorization", "cookie", "token", "secret", "apikey")
_SECRET_KEY_PARTS = ("password", "secret", "token", "apikey")


def _normalise_key(value: str) -> str:
    return "".join(character for character in value.lower() if character.isalnum())


class APIEndpointCreate(BaseModel):
    environment_id: int
    name: str
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    url: str
    description: str | None = None
    headers: dict[str, str] | None = None
    query_params: dict[str, str] | None = None
    request_body: Any = None
    auth_type: Literal["none", "bearer", "basic", "api_key"] = "none"
    auth_config: dict[str, str] | None = None

    @field_validator("headers")
    @classmethod
    def reject_secret_headers(cls, value):
        for key in value or {}:
            normalized = _normalise_key(key)
            if any(part in normalized for part in _SECRET_HEADER_PARTS):
                raise ValueError(
                    "Put credentials in auth_config using environment variable names"
                )
        return value

    @field_validator("query_params")
    @classmethod
    def reject_secret_query_parameters(cls, value):
        for key in value or {}:
            normalized = _normalise_key(key)
            if any(part in normalized for part in _SECRET_KEY_PARTS):
                raise ValueError("Do not store secret values in query parameters")
        return value

    @model_validator(mode="after")
    def validate_auth_config(self):
        config = self.auth_config or {}
        required = {
            "none": (),
            "bearer": ("token_env",),
            "basic": ("username", "password_env"),
            "api_key": ("header_name", "value_env"),
        }[self.auth_type]

        missing = [key for key in required if not config.get(key)]
        if missing:
            raise ValueError(
                f"auth_config is missing required keys: {', '.join(missing)}"
            )

        if self.auth_type == "none" and config:
            raise ValueError("auth_config must be empty when auth_type is 'none'")

        for key in ("token_env", "password_env", "value_env"):
            variable_name = config.get(key)
            if variable_name and re.fullmatch(r"[A-Z_][A-Z0-9_]*", variable_name) is None:
                raise ValueError(f"{key} must be an uppercase environment variable name")

        return self


class APIEndpointResponse(BaseModel):
    id: int
    environment_id: int
    name: str
    method: str
    url: str
    description: str | None = None
    auth_type: str = "none"

    model_config = ConfigDict(from_attributes=True)
