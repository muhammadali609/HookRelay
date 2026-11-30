"""Business logic for receiving and querying webhook events."""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.models.webhook_event import WebhookEvent


def receive_event(
    db: Session,
    source: str,
    payload: dict[str, Any],
) -> tuple[WebhookEvent, bool]:
    """
    Persist an incoming webhook event.

    Returns (event, is_duplicate):
    - is_duplicate=True means the event was already received (idempotency match).
    - is_duplicate=False means it was freshly stored.

    Idempotency is enforced by the (source, external_event_id) unique constraint in
    the database — the DB is the source of truth, not application-level checks.
    """
    event_type = payload.get("type") or "unknown"
    raw_id = payload.get("id")
    external_event_id = str(raw_id) if raw_id is not None else None

    new_event = WebhookEvent(
        source=source,
        external_event_id=external_event_id,
        event_type=event_type,
        payload=payload,
        status="received",
    )

    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        return new_event, False
    except IntegrityError:
        db.rollback()
        # Duplicate detected via unique constraint — fetch and return the existing event
        existing = (
            db.query(WebhookEvent)
            .filter(
                WebhookEvent.source == source,
                WebhookEvent.external_event_id == external_event_id,
            )
            .first()
        )
        return existing, True


def list_events(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    source: str | None = None,
    event_type: str | None = None,
    status: str | None = None,
) -> tuple[list[WebhookEvent], int]:
    """Return (events, total_count) with optional filtering."""
    query = db.query(WebhookEvent)

    if source:
        query = query.filter(WebhookEvent.source == source)
    if event_type:
        query = query.filter(WebhookEvent.event_type == event_type)
    if status:
        query = query.filter(WebhookEvent.status == status)

    total = query.count()
    events = query.order_by(WebhookEvent.id.desc()).offset(skip).limit(limit).all()
    return events, total


def get_event_by_id(db: Session, event_id: int) -> WebhookEvent | None:
    return db.query(WebhookEvent).filter(WebhookEvent.id == event_id).first()
