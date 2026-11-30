"""Tests for the delivery workflow: listing, detail, replay, and delivery service."""

from unittest.mock import MagicMock, patch

import httpx
import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _create_destination(client, auth_headers, name="Test Dest", url="https://example.com/hook"):
    r = client.post("/destinations", json={"name": name, "url": url}, headers=auth_headers)
    assert r.status_code == 201
    return r.json()


def _send_webhook(client, source="stripe", payload=None):
    payload = payload or {"id": "evt_1", "type": "payment.succeeded"}
    r = client.post(f"/webhooks/{source}", json=payload)
    assert r.status_code == 201
    return r.json()


# ---------------------------------------------------------------------------
# Delivery listing
# ---------------------------------------------------------------------------

def test_list_deliveries_requires_auth(client):
    r = client.get("/deliveries")
    assert r.status_code == 401


def test_list_deliveries_empty(client, auth_headers):
    r = client.get("/deliveries", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 0
    assert body["items"] == []


def test_list_deliveries_after_webhook(client, auth_headers):
    _create_destination(client, auth_headers)
    _send_webhook(client)

    r = client.get("/deliveries", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    d = body["items"][0]
    assert d["status"] == "pending"
    assert d["attempt_count"] == 0


def test_list_deliveries_pagination(client, auth_headers):
    _create_destination(client, auth_headers)
    for i in range(5):
        _send_webhook(client, payload={"id": f"e{i}", "type": "event"})

    r = client.get("/deliveries?skip=0&limit=2", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2


def test_list_deliveries_filter_by_status(client, auth_headers):
    _create_destination(client, auth_headers)
    _send_webhook(client)

    r = client.get("/deliveries?status=pending", headers=auth_headers)
    assert r.status_code == 200
    items = r.json()["items"]
    assert all(d["status"] == "pending" for d in items)


# ---------------------------------------------------------------------------
# Delivery detail
# ---------------------------------------------------------------------------

def test_get_delivery_requires_auth(client):
    r = client.get("/deliveries/1")
    assert r.status_code == 401


def test_get_delivery_not_found(client, auth_headers):
    r = client.get("/deliveries/99999", headers=auth_headers)
    assert r.status_code == 404


def test_get_delivery_detail(client, auth_headers):
    _create_destination(client, auth_headers)
    _send_webhook(client)

    deliveries = client.get("/deliveries", headers=auth_headers).json()["items"]
    delivery_id = deliveries[0]["id"]

    r = client.get(f"/deliveries/{delivery_id}", headers=auth_headers)
    assert r.status_code == 200
    d = r.json()
    assert d["id"] == delivery_id
    assert "attempts" in d
    assert isinstance(d["attempts"], list)


# ---------------------------------------------------------------------------
# Event replay
# ---------------------------------------------------------------------------

def test_replay_no_destinations(client, auth_headers):
    event = _send_webhook(client)
    r = client.post(f"/webhooks/{event['id']}/replay", json={}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json() == []


def test_replay_with_active_destination(client, auth_headers):
    _create_destination(client, auth_headers)
    event = _send_webhook(client)

    r = client.post(f"/webhooks/{event['id']}/replay", json={}, headers=auth_headers)
    assert r.status_code == 200
    replayed = r.json()
    assert len(replayed) == 1
    assert replayed[0]["status"] == "pending"
    assert replayed[0]["event_id"] == event["id"]


def test_replay_skips_inactive_destinations(client, auth_headers):
    dest = _create_destination(client, auth_headers)
    # Deactivate it
    client.patch(f"/destinations/{dest['id']}", json={"is_active": False}, headers=auth_headers)

    event = _send_webhook(client)
    r = client.post(f"/webhooks/{event['id']}/replay", json={}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json() == []


def test_replay_nonexistent_event(client, auth_headers):
    r = client.post("/webhooks/99999/replay", json={}, headers=auth_headers)
    assert r.status_code == 404


def test_replay_requires_auth(client):
    r = client.post("/webhooks/1/replay", json={})
    assert r.status_code == 401


def test_replay_to_specific_destination(client, auth_headers):
    dest1 = _create_destination(client, auth_headers, name="D1", url="https://example.com/h1")
    dest2 = _create_destination(client, auth_headers, name="D2", url="https://example.com/h2")
    event = _send_webhook(client)

    # Replay only to dest1
    r = client.post(
        f"/webhooks/{event['id']}/replay",
        json={"destination_ids": [dest1["id"]]},
        headers=auth_headers,
    )
    assert r.status_code == 200
    replayed = r.json()
    assert len(replayed) == 1
    assert replayed[0]["destination_id"] == dest1["id"]


# ---------------------------------------------------------------------------
# Delivery service (mocked HTTP)
# ---------------------------------------------------------------------------

def test_attempt_delivery_success(db):
    """Delivery service marks status=delivered on a 200 response."""
    from backend.app.models.delivery import Delivery, DeliveryAttempt
    from backend.app.models.destination import Destination
    from backend.app.models.webhook_event import WebhookEvent
    from backend.app.services.delivery_service import attempt_delivery

    # Create the required objects directly in the test DB
    event = WebhookEvent(source="test", event_type="ping", payload={"ping": True}, status="received")
    dest = Destination(
        name="Test", url="https://example.com/hook", is_active=True, signing_secret="secret"
    )
    db.add(event)
    db.add(dest)
    db.commit()
    db.refresh(event)
    db.refresh(dest)

    delivery = Delivery(event_id=event.id, destination_id=dest.id, status="pending", attempt_count=0)
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    # Wire up relationships that SQLAlchemy normally resolves via FK
    delivery.event = event
    delivery.destination = dest

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "ok"

    with patch("httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value.__enter__.return_value = mock_client
        mock_client.post.return_value = mock_response

        result = attempt_delivery(db, delivery)

    assert result is True
    db.refresh(delivery)
    assert delivery.status == "delivered"
    assert delivery.attempt_count == 1

    attempts = db.query(DeliveryAttempt).filter(DeliveryAttempt.delivery_id == delivery.id).all()
    assert len(attempts) == 1
    assert attempts[0].response_status_code == 200


def test_attempt_delivery_failure(db):
    """Delivery service returns False on a 500 response and records the attempt."""
    from backend.app.models.delivery import Delivery, DeliveryAttempt
    from backend.app.models.destination import Destination
    from backend.app.models.webhook_event import WebhookEvent
    from backend.app.services.delivery_service import attempt_delivery

    event = WebhookEvent(source="test", event_type="ping", payload={"ping": True}, status="received")
    dest = Destination(name="Test", url="https://example.com/hook", is_active=True, signing_secret="sec")
    db.add(event)
    db.add(dest)
    db.commit()
    db.refresh(event)
    db.refresh(dest)

    delivery = Delivery(event_id=event.id, destination_id=dest.id, status="pending", attempt_count=0)
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    delivery.event = event
    delivery.destination = dest

    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"

    with patch("httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value.__enter__.return_value = mock_client
        mock_client.post.return_value = mock_response

        result = attempt_delivery(db, delivery)

    assert result is False
    db.refresh(delivery)
    assert delivery.status != "delivered"
    assert delivery.attempt_count == 1

    attempts = db.query(DeliveryAttempt).filter(DeliveryAttempt.delivery_id == delivery.id).all()
    assert len(attempts) == 1
    assert attempts[0].response_status_code == 500


def test_attempt_delivery_timeout(db):
    """Network timeout is recorded as an error, not a crash."""
    from backend.app.models.delivery import Delivery, DeliveryAttempt
    from backend.app.models.destination import Destination
    from backend.app.models.webhook_event import WebhookEvent
    from backend.app.services.delivery_service import attempt_delivery

    event = WebhookEvent(source="test", event_type="ping", payload={}, status="received")
    dest = Destination(name="Test", url="https://example.com/hook", is_active=True, signing_secret="sec")
    db.add(event)
    db.add(dest)
    db.commit()
    db.refresh(event)
    db.refresh(dest)

    delivery = Delivery(event_id=event.id, destination_id=dest.id, status="pending", attempt_count=0)
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    delivery.event = event
    delivery.destination = dest

    with patch("httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value.__enter__.return_value = mock_client
        mock_client.post.side_effect = httpx.TimeoutException("timed out")

        result = attempt_delivery(db, delivery)

    assert result is False
    db.refresh(delivery)
    assert delivery.error_message == "Request timed out"

    attempts = db.query(DeliveryAttempt).filter(DeliveryAttempt.delivery_id == delivery.id).all()
    assert len(attempts) == 1
    assert attempts[0].error_message == "Request timed out"


def test_attempt_delivery_ssrf_blocked(db):
    """SSRF-blocked destination is marked failed immediately."""
    from backend.app.models.delivery import Delivery, DeliveryAttempt
    from backend.app.models.destination import Destination
    from backend.app.models.webhook_event import WebhookEvent
    from backend.app.services.delivery_service import attempt_delivery

    event = WebhookEvent(source="test", event_type="ping", payload={}, status="received")
    # Bypass destination_service validation — write directly to DB
    dest = Destination(
        name="Evil", url="http://192.168.1.1/steal", is_active=True, signing_secret="sec"
    )
    db.add(event)
    db.add(dest)
    db.commit()
    db.refresh(event)
    db.refresh(dest)

    delivery = Delivery(event_id=event.id, destination_id=dest.id, status="pending", attempt_count=0)
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    delivery.event = event
    delivery.destination = dest

    result = attempt_delivery(db, delivery)

    assert result is False
    db.refresh(delivery)
    assert delivery.status == "failed"
    assert "unsafe" in (delivery.error_message or "").lower()


def test_celery_backoff_delays():
    """Backoff delays increase with exponential pattern and are capped."""
    from backend.app.workers.tasks import _backoff_delay
    from backend.app.core.config import settings

    assert _backoff_delay(1) == 0
    assert _backoff_delay(2) == settings.INITIAL_RETRY_DELAY_SECONDS
    assert _backoff_delay(3) == settings.INITIAL_RETRY_DELAY_SECONDS * 4
    assert _backoff_delay(10) <= settings.MAX_RETRY_DELAY_SECONDS
