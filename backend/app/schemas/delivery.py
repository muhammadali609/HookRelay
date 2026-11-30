from datetime import datetime

from pydantic import BaseModel


class DeliveryAttemptResponse(BaseModel):
    id: int
    attempt_number: int
    response_status_code: int | None
    response_body: str | None
    error_message: str | None
    duration_ms: int | None
    attempted_at: datetime

    model_config = {"from_attributes": True}


class DeliveryResponse(BaseModel):
    id: int
    event_id: int
    destination_id: int
    status: str
    attempt_count: int
    response_status_code: int | None
    response_body: str | None
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    duration_ms: int | None
    next_retry_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DeliveryDetailResponse(DeliveryResponse):
    attempts: list[DeliveryAttemptResponse] = []


class DeliveryListResponse(BaseModel):
    items: list[DeliveryResponse]
    total: int
    skip: int
    limit: int


class ReplayRequest(BaseModel):
    destination_ids: list[int] | None = None  # None means replay to all active destinations
