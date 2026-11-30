"""Tests for webhook ingestion and retrieval endpoints."""

import pytest


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_receive_webhook_success(client):
    r = client.post("/webhooks/stripe", json={"id": "evt_123", "type": "payment.succeeded", "amount": 4200})
    assert r.status_code == 201
    data = r.json()
    assert data["source"] == "stripe"
    assert data["event_type"] == "payment.succeeded"
    assert data["status"] == "received"
    assert "id" in data


def test_receive_webhook_missing_type(client):
    r = client.post("/webhooks/github", json={"ref": "refs/heads/main"})
    assert r.status_code == 201
    assert r.json()["event_type"] == "unknown"


def test_receive_webhook_missing_external_id(client):
    r = client.post("/webhooks/github", json={"action": "pushed"})
    assert r.status_code == 201


def test_receive_webhook_duplicate(client):
    payload = {"id": "evt_dup", "type": "charge.created"}
    r1 = client.post("/webhooks/stripe", json=payload)
    r2 = client.post("/webhooks/stripe", json=payload)
    assert r1.status_code == 201
    assert r2.status_code == 201
    # Both return the same event ID — not a new record
    assert r1.json()["id"] == r2.json()["id"]
    assert "Duplicate" in r2.json()["message"]


def test_list_webhooks_requires_auth(client):
    r = client.get("/webhooks")
    assert r.status_code == 401


def test_list_webhooks(client, auth_headers):
    client.post("/webhooks/stripe", json={"id": "e1", "type": "charge.created"})
    client.post("/webhooks/stripe", json={"id": "e2", "type": "charge.refunded"})
    r = client.get("/webhooks", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2


def test_list_webhooks_pagination(client, auth_headers):
    for i in range(5):
        client.post("/webhooks/stripe", json={"id": f"e{i}", "type": "event"})
    r = client.get("/webhooks?skip=0&limit=2", headers=auth_headers)
    assert r.status_code == 200
    assert len(r.json()["items"]) == 2


def test_list_webhooks_filter_source(client, auth_headers):
    client.post("/webhooks/stripe", json={"id": "s1", "type": "payment"})
    client.post("/webhooks/github", json={"id": "g1", "type": "push"})
    r = client.get("/webhooks?source=stripe", headers=auth_headers)
    assert r.status_code == 200
    items = r.json()["items"]
    assert all(i["source"] == "stripe" for i in items)


def test_get_webhook_by_id(client, auth_headers):
    r = client.post("/webhooks/stripe", json={"id": "ev1", "type": "payment"})
    event_id = r.json()["id"]
    r2 = client.get(f"/webhooks/{event_id}", headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["id"] == event_id


def test_get_webhook_not_found(client, auth_headers):
    r = client.get("/webhooks/99999", headers=auth_headers)
    assert r.status_code == 404
