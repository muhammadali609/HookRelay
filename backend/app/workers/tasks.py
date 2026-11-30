"""Celery task definitions for async webhook delivery and retries.

The retry policy uses exponential backoff:
  attempt 1 → immediate
  attempt 2 → 10s
  attempt 3 → 40s
  attempt 4 → 160s
  attempt 5 → 640s (capped at MAX_RETRY_DELAY_SECONDS)
"""

import math
from datetime import datetime, timedelta, timezone

from celery import Celery

from backend.app.core.config import settings
from backend.app.database import SessionLocal
from backend.app.models.delivery import Delivery
from backend.app.services.delivery_service import attempt_delivery

celery_app = Celery(
    "hookrelay",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,          # Acknowledge after the task completes, not before
    worker_prefetch_multiplier=1,  # One task at a time per worker to avoid duplicate work
    task_time_limit=120,           # Hard kill after 2 minutes
    task_soft_time_limit=90,       # Raise SoftTimeLimitExceeded after 90 seconds
)


def _backoff_delay(attempt_number: int) -> int:
    """
    Exponential backoff: initial_delay * (4 ^ (attempt - 1)), capped at max.
    attempt 1 → 0s (dispatch immediately for first retry after initial failure)
    attempt 2 → 10s
    attempt 3 → 40s
    attempt 4 → 160s
    attempt 5+ → capped at MAX_RETRY_DELAY_SECONDS
    """
    if attempt_number <= 1:
        return 0
    delay = settings.INITIAL_RETRY_DELAY_SECONDS * (4 ** (attempt_number - 2))
    return min(delay, settings.MAX_RETRY_DELAY_SECONDS)


@celery_app.task(bind=True, max_retries=None, name="deliver_webhook")
def deliver_webhook(self, delivery_id: int) -> dict:
    """
    Attempt to deliver a single Delivery record to its destination.
    Schedules a retry with exponential backoff if the delivery fails.
    """
    db = SessionLocal()
    try:
        delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
        if not delivery:
            return {"error": f"Delivery {delivery_id} not found"}

        # Prevent processing a delivery that is already finished
        if delivery.status in ("delivered", "failed"):
            return {"status": delivery.status, "skipped": True}

        success = attempt_delivery(db, delivery)

        if success:
            return {"status": "delivered", "delivery_id": delivery_id}

        # Decide whether to retry or give up
        next_attempt = delivery.attempt_count + 1
        if next_attempt > settings.MAX_RETRY_ATTEMPTS:
            delivery.status = "failed"
            delivery.error_message = (
                f"Exhausted {settings.MAX_RETRY_ATTEMPTS} retry attempts"
            )
            db.commit()
            return {"status": "failed", "delivery_id": delivery_id}

        delay = _backoff_delay(next_attempt)
        delivery.status = "retrying"
        delivery.next_retry_at = datetime.now(timezone.utc) + timedelta(seconds=delay)
        db.commit()

        # Schedule the next attempt
        deliver_webhook.apply_async(args=[delivery_id], countdown=delay)
        return {
            "status": "retrying",
            "delivery_id": delivery_id,
            "retry_in_seconds": delay,
        }

    finally:
        db.close()


@celery_app.task(name="dispatch_deliveries")
def dispatch_deliveries(event_id: int) -> dict:
    """
    Look up all pending Delivery records for an event and queue them for delivery.
    Called right after a webhook event is received and its deliveries are created.
    """
    from backend.app.models.delivery import Delivery as DeliveryModel

    db = SessionLocal()
    try:
        pending = (
            db.query(DeliveryModel)
            .filter(
                DeliveryModel.event_id == event_id,
                DeliveryModel.status == "pending",
            )
            .all()
        )
        dispatched = []
        for delivery in pending:
            deliver_webhook.delay(delivery.id)
            dispatched.append(delivery.id)
        return {"event_id": event_id, "dispatched": dispatched}
    finally:
        db.close()
