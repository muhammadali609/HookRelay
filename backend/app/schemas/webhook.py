from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WebhookEventResponse(BaseModel):
    id: int
    source: str
    external_event_id: str | None
    event_type: str
    payload: dict[str, Any]
    status: str
    received_at: datetime

    model_config = {"from_attributes": True}


class WebhookListResponse(BaseModel):
    items: list[WebhookEventResponse]
    total: int
    skip: int
    limit: int


class WebhookIngestionResponse(BaseModel):
    id: int
    source: str
    event_type: str
    status: str
    message: str
