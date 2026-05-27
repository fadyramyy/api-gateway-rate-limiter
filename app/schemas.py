from datetime import datetime
from pydantic import BaseModel, Field


class ApiKeyCreate(BaseModel):
    owner_name: str = Field(..., min_length=2, max_length=120)
    rate_limit: int = Field(default=10, ge=1, le=10000)


class ApiKeyCreated(BaseModel):
    id: int
    owner_name: str
    api_key: str
    key_prefix: str
    rate_limit: int
    is_active: bool
    created_at: datetime


class ApiKeyPublic(BaseModel):
    id: int
    owner_name: str
    key_prefix: str
    rate_limit: int
    is_active: bool
    created_at: datetime


class ProxyRequest(BaseModel):
    target_url: str = Field(..., examples=["https://httpbin.org/get"])
    method: str = Field(default="GET", examples=["GET", "POST"])
    json_body: dict | None = None


class ProxyResponse(BaseModel):
    requested_url: str
    upstream_status_code: int
    data: object


class UsageSummary(BaseModel):
    api_key_id: int
    owner_name: str
    key_prefix: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    rate_limit: int
    is_active: bool


class RequestLogPublic(BaseModel):
    id: int
    api_key_id: int
    path: str
    method: str
    status_code: int
    client_ip: str | None
    user_agent: str | None
    created_at: datetime
