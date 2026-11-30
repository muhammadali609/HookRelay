"""Tests for destination management endpoints."""

import pytest


def test_create_destination(client, auth_headers):
    r = client.post(
        "/destinations",
        json={"name": "My Server", "url": "https://example.com/webhook"},
        headers=auth_headers,
    )
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "My Server"
    assert data["url"] == "https://example.com/webhook"
    assert data["is_active"] is True
    assert "signing_secret" not in data  # must never be exposed


def test_create_destination_invalid_url(client, auth_headers):
    r = client.post(
        "/destinations",
        json={"name": "Bad", "url": "ftp://example.com/wh"},
        headers=auth_headers,
    )
    assert r.status_code == 422


def test_create_destination_ssrf_blocked(client, auth_headers):
    r = client.post(
        "/destinations",
        json={"name": "Internal", "url": "http://192.168.1.100/hook"},
        headers=auth_headers,
    )
    assert r.status_code == 422


def test_create_destination_localhost_blocked(client, auth_headers):
    r = client.post(
        "/destinations",
        json={"name": "Local", "url": "http://localhost/hook"},
        headers=auth_headers,
    )
    assert r.status_code == 422


def test_list_destinations(client, auth_headers):
    # Use example.com subpaths which all resolve to the same public IP
    client.post("/destinations", json={"name": "D1", "url": "https://example.com/hook1"}, headers=auth_headers)
    client.post("/destinations", json={"name": "D2", "url": "https://example.com/hook2"}, headers=auth_headers)
    r = client.get("/destinations", headers=auth_headers)
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_get_destination(client, auth_headers):
    r = client.post("/destinations", json={"name": "D", "url": "https://example.com/hook3"}, headers=auth_headers)
    assert r.status_code == 201
    dest_id = r.json()["id"]
    r2 = client.get(f"/destinations/{dest_id}", headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["id"] == dest_id


def test_get_destination_not_found(client, auth_headers):
    r = client.get("/destinations/99999", headers=auth_headers)
    assert r.status_code == 404


def test_update_destination(client, auth_headers):
    r = client.post("/destinations", json={"name": "Old", "url": "https://example.com/hook4"}, headers=auth_headers)
    assert r.status_code == 201
    dest_id = r.json()["id"]
    r2 = client.patch(f"/destinations/{dest_id}", json={"name": "New"}, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["name"] == "New"


def test_deactivate_destination(client, auth_headers):
    r = client.post("/destinations", json={"name": "D", "url": "https://example.com/hook5"}, headers=auth_headers)
    assert r.status_code == 201
    dest_id = r.json()["id"]
    r2 = client.patch(f"/destinations/{dest_id}", json={"is_active": False}, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["is_active"] is False


def test_delete_destination(client, auth_headers):
    r = client.post("/destinations", json={"name": "D", "url": "https://example.com/hook6"}, headers=auth_headers)
    assert r.status_code == 201
    dest_id = r.json()["id"]
    r2 = client.delete(f"/destinations/{dest_id}", headers=auth_headers)
    assert r2.status_code == 204
    r3 = client.get(f"/destinations/{dest_id}", headers=auth_headers)
    assert r3.status_code == 404


def test_destinations_require_auth(client):
    r = client.get("/destinations")
    assert r.status_code == 401
