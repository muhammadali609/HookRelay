from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.delivery import DeliveryResponse, ReplayRequest
from backend.app.schemas.webhook import (
    WebhookEventResponse,
    WebhookIngestionResponse,
    WebhookListResponse,
)
from backend.app.services import delivery_service, webhook_service

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/{source}", response_model=WebhookIngestionResponse, status_code=status.HTTP_201_CREATED)
def receive_webhook(
    source: str,
    payload: dict[str, Any],
    db: Session = Depends(get_db),
):
    """Accept an incoming webhook from an external service and queue it for delivery."""
    try:
        event, is_duplicate = webhook_service.receive_event(db, source, payload)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store webhook event",
        )

    if is_duplicate:
        return WebhookIngestionResponse(
            id=event.id,
            source=event.source,
            event_type=event.event_type,
            status=event.status,
            message="Duplicate event — already received",
        )

    # Create pending delivery records for all active destinations
    deliveries = delivery_service.create_pending_deliveries(db, event)

    # Queue async delivery (fire-and-forget via Celery)
    # We import here to avoid circular imports and to make the worker optional
    try:
        from backend.app.workers.tasks import dispatch_deliveries
        dispatch_deliveries.delay(event.id)
    except Exception:
        # Redis may not be running in development — log and continue
        pass

    return WebhookIngestionResponse(
        id=event.id,
        source=event.source,
        event_type=event.event_type,
        status=event.status,
        message="Webhook received and queued for delivery",
    )


@router.get("", response_model=WebhookListResponse)
def list_webhooks(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    source: str | None = Query(default=None),
    event_type: str | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List webhook events with optional filtering and pagination. Requires authentication."""
    events, total = webhook_service.list_events(
        db, skip=skip, limit=limit, source=source, event_type=event_type, status=status
    )
    return WebhookListResponse(
        items=[WebhookEventResponse.model_validate(e) for e in events],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{event_id}", response_model=WebhookEventResponse)
def get_webhook(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Retrieve a single webhook event by its internal ID. Requires authentication."""
    event = webhook_service.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Webhook event {event_id} not found",
        )
    return WebhookEventResponse.model_validate(event)


@router.post("/{event_id}/replay", response_model=list[DeliveryResponse])
def replay_webhook(
    event_id: int,
    body: ReplayRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Replay a stored event to one or all active destinations. Requires authentication."""
    event = webhook_service.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Event {event_id} not found")

    new_deliveries = delivery_service.replay_event(db, event, body.destination_ids)

    # Queue the replayed deliveries
    try:
        from backend.app.workers.tasks import deliver_webhook
        for d in new_deliveries:
            deliver_webhook.delay(d.id)
    except Exception:
        pass

    return [DeliveryResponse.model_validate(d) for d in new_deliveries]
