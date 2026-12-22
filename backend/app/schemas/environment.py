from ipaddress import ip_address
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _hostname(url: str) -> str:
    parsed = urlsplit(url)
    return (parsed.hostname or "").rstrip(".").lower()


def _validate_target_url(url: str) -> str:
    parsed = urlsplit(url)
    host = _hostname(url)
    if parsed.scheme not in {"http", "https"} or not host:
        raise ValueError("base_url must be an absolute HTTP or HTTPS URL")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("base_url must not contain credentials")
    if parsed.query or parsed.fragment:
        raise ValueError("base_url must not contain a query or fragment")
    if parsed.scheme == "http":
        try:
            is_loopback = ip_address(host).is_loopback
        except ValueError:
            is_loopback = host == "localhost"
        if not is_loopback:
            raise ValueError("HTTP is allowed only for localhost development targets")
    return url


class EnvironmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    base_url: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)
    allowed_hosts: list[str] | None = None
    enabled: bool = True

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, value: str) -> str:
        return _validate_target_url(value)

    @model_validator(mode="after")
    def configure_allowed_hosts(self):
        base_host = _hostname(self.base_url)
        if self.allowed_hosts is None:
            self.allowed_hosts = [base_host]
        normalized = [host.strip().rstrip(".").lower() for host in self.allowed_hosts]
        if not normalized or any(not host or "://" in host or "/" in host for host in normalized):
            raise ValueError("allowed_hosts must contain hostnames only")
        if base_host not in normalized:
            raise ValueError("allowed_hosts must include the base_url hostname")
        self.allowed_hosts = sorted(set(normalized))
        return self


class EnvironmentResponse(BaseModel):
    id: int
    name: str
    base_url: str
    description: str | None = None
    allowed_hosts: list[str]
    enabled: bool

    model_config = ConfigDict(from_attributes=True)
