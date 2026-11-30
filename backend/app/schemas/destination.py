from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator


class DestinationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    url: str = Field(..., description="HTTPS or HTTP destination URL")
    description: str | None = Field(None, max_length=1000)
    # Optional signing secret — if omitted, we generate one automatically
    signing_secret: str | None = Field(None, min_length=8, max_length=255)

    @field_validator("url")
    @classmethod
    def validate_url_scheme(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v


class DestinationUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    url: str | None = None
    description: str | None = None
    signing_secret: str | None = None
    is_active: bool | None = None

    @field_validator("url")
    @classmethod
    def validate_url_scheme(cls, v: str | None) -> str | None:
        if v is not None and not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v


class DestinationResponse(BaseModel):
    id: int
    name: str
    url: str
    description: str | None
    is_active: bool
    # signing_secret is intentionally excluded — never expose it via API
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
