"""Business logic for delivery tracking and event replay."""

import hashlib
import hmac
import json
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.delivery import Delivery, DeliveryAttempt
from backend.app.models.destination import Destination
from backend.app.models.webhook_event import WebhookEvent
from backend.app.utils.ssrf import is_safe_destination_url


def create_pending_deliveries(
    db: Session, event: WebhookEvent
) -> list[Delivery]:
    """Create a Delivery record (status=pending) for each active destination."""
    destinations = (
        db.query(Destination).filter(Destination.is_active == True).all()
    )
    deliveries = []
    for dest in destinations:
        delivery = Delivery(
            event_id=event.id,
            destination_id=dest.id,
            status="pending",
            attempt_count=0,
        )
        db.add(delivery)
        deliveries.append(delivery)
    db.commit()
    for d in deliveries:
        db.refresh(d)
    return deliveries


def _build_signature(payload_bytes: bytes, secret: str) -> str:
    """HMAC-SHA256 signature matching GitHub's webhook signature format."""
    mac = hmac.new(secret.encode(), payload_bytes, hashlib.sha256)
    return f"sha256={mac.hexdigest()}"


def attempt_delivery(db: Session, delivery: Delivery) -> bool:
    """
    Send the event payload to the destination.
    Returns True if the delivery succeeded (2xx), False otherwise.
    Records a DeliveryAttempt row every time.
    """
    destination = delivery.destination
    event = delivery.event

    safe, reason = is_safe_destination_url(destination.url)
    if not safe:
        _record_attempt(db, delivery, error_message=f"SSRF blocked: {reason}")
        _mark_failed(db, delivery, f"Destination URL is unsafe: {reason}")
        return False

    payload_bytes = json.dumps(event.payload).encode()

    headers = {
        "Content-Type": "application/json",
        "User-Agent": "HookRelay/1.0",
        "X-HookRelay-Event-ID": str(event.id),
        "X-HookRelay-Event-Type": event.event_type,
        "X-HookRelay-Delivery-ID": str(delivery.id),
        "X-HookRelay-Timestamp": datetime.now(timezone.utc).isoformat(),
    }

    if destination.signing_secret:
        headers["X-HookRelay-Signature"] = _build_signature(
            payload_bytes, destination.signing_secret
        )

    delivery.status = "processing"
    delivery.started_at = datetime.now(timezone.utc)
    db.commit()

    start_ms = _now_ms()
    attempt_number = delivery.attempt_count + 1
    response_status = None
    response_body = None
    error_message = None

    try:
        # follow_redirects=False prevents SSRF bypass via open redirect chains
        with httpx.Client(timeout=settings.DELIVERY_TIMEOUT_SECONDS, follow_redirects=False) as client:
            response = client.post(destination.url, content=payload_bytes, headers=headers)
        response_status = response.status_code
        response_body = response.text[:1000]
        success = 200 <= response_status < 300
    except httpx.TimeoutException:
        error_message = "Request timed out"
        success = False
    except httpx.RequestError as exc:
        error_message = f"Network error: {type(exc).__name__}"
        success = False

    duration_ms = _now_ms() - start_ms
    delivery.attempt_count = attempt_number
    delivery.response_status_code = response_status
    delivery.response_body = response_body
    delivery.duration_ms = duration_ms
    delivery.completed_at = datetime.now(timezone.utc)

    _record_attempt(
        db,
        delivery,
        attempt_number=attempt_number,
        response_status_code=response_status,
        response_body=response_body,
        error_message=error_message,
        duration_ms=duration_ms,
    )

    if success:
        delivery.status = "delivered"
        delivery.error_message = None
    else:
        delivery.error_message = error_message or f"HTTP {response_status}"
        # Caller (Celery task) is responsible for scheduling the next retry

    db.commit()
    return success


def _record_attempt(
    db: Session,
    delivery: Delivery,
    *,
    attempt_number: int | None = None,
    response_status_code: int | None = None,
    response_body: str | None = None,
    error_message: str | None = None,
    duration_ms: int | None = None,
) -> None:
    attempt = DeliveryAttempt(
        delivery_id=delivery.id,
        attempt_number=attempt_number or (delivery.attempt_count + 1),
        response_status_code=response_status_code,
        response_body=response_body,
        error_message=error_message,
        duration_ms=duration_ms,
    )
    db.add(attempt)
    db.commit()


def _mark_failed(db: Session, delivery: Delivery, reason: str) -> None:
    delivery.status = "failed"
    delivery.error_message = reason
    delivery.completed_at = datetime.now(timezone.utc)
    db.commit()


def _now_ms() -> int:
    return int(datetime.now(timezone.utc).timestamp() * 1000)


def list_deliveries(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    event_id: int | None = None,
    destination_id: int | None = None,
    status: str | None = None,
) -> tuple[list[Delivery], int]:
    query = db.query(Delivery)
    if event_id:
        query = query.filter(Delivery.event_id == event_id)
    if destination_id:
        query = query.filter(Delivery.destination_id == destination_id)
    if status:
        query = query.filter(Delivery.status == status)
    total = query.count()
    items = query.order_by(Delivery.id.desc()).offset(skip).limit(limit).all()
    return items, total


def get_delivery(db: Session, delivery_id: int) -> Delivery | None:
    return db.query(Delivery).filter(Delivery.id == delivery_id).first()


def replay_event(
    db: Session, event: WebhookEvent, destination_ids: list[int] | None = None
) -> list[Delivery]:
    """
    Create new Delivery records for a previously received event.
    Does NOT modify the original event or its old deliveries.
    """
    if destination_ids:
        destinations = (
            db.query(Destination)
            .filter(Destination.id.in_(destination_ids), Destination.is_active == True)
            .all()
        )
    else:
        destinations = db.query(Destination).filter(Destination.is_active == True).all()

    new_deliveries = []
    for dest in destinations:
        delivery = Delivery(
            event_id=event.id,
            destination_id=dest.id,
            status="pending",
            attempt_count=0,
        )
        db.add(delivery)
        new_deliveries.append(delivery)

    db.commit()
    for d in new_deliveries:
        db.refresh(d)
    return new_deliveries
