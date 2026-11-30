"""Shared pytest fixtures."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.database import Base, get_db
# Import all models so their tables are registered on Base.metadata
import backend.app.models  # noqa: F401
from backend.app.main import app

# In-memory SQLite for tests with StaticPool so all sessions share one connection.
# Without StaticPool, each new connection gets an empty database (SQLite in-memory).
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def reset_db():
    """Create all tables before each test, drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db):
    """FastAPI test client with the database session overridden to use SQLite."""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def mock_celery_dispatch(monkeypatch):
    """Prevent Celery from trying to connect to Redis during tests.
    Background delivery is an integration concern tested separately.
    """
    from unittest.mock import MagicMock
    try:
        from backend.app.workers import tasks
        monkeypatch.setattr(tasks.deliver_webhook, "delay", MagicMock())
        monkeypatch.setattr(tasks.dispatch_deliveries, "delay", MagicMock())
    except Exception:
        pass


@pytest.fixture
def admin_token(client, db):
    """Create an admin user and return a valid JWT token."""
    from backend.app.core.security import hash_password
    from backend.app.models.user import User

    user = User(
        username="admin",
        email="admin@example.com",
        hashed_password=hash_password("testpassword"),
        is_active=True,
        is_admin=True,
    )
    db.add(user)
    db.commit()

    response = client.post("/auth/login", json={"username": "admin", "password": "testpassword"})
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
