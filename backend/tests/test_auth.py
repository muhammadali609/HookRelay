"""Tests for authentication."""


def test_login_success(client, admin_token):
    assert isinstance(admin_token, str)
    assert len(admin_token) > 10


def test_login_wrong_password(client, db):
    from backend.app.core.security import hash_password
    from backend.app.models.user import User

    db.add(User(username="u", email="u@e.com", hashed_password=hash_password("correct")))
    db.commit()

    r = client.post("/auth/login", json={"username": "u", "password": "wrong"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/auth/login", json={"username": "nobody", "password": "x"})
    assert r.status_code == 401


def test_get_me(client, auth_headers):
    r = client.get("/auth/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["username"] == "admin"


def test_protected_endpoint_no_token(client):
    r = client.get("/webhooks")
    assert r.status_code == 401


def test_protected_endpoint_bad_token(client):
    r = client.get("/webhooks", headers={"Authorization": "Bearer badtoken"})
    assert r.status_code == 401
