# HookRelay

A reliable webhook management and delivery platform built with FastAPI, PostgreSQL, Celery, and React.

HookRelay acts as a resilient buffer between event senders (Stripe, GitHub, Shopify, etc.) and your backend services. It receives incoming webhooks, persists them safely, forwards them to configured destinations with automatic retry logic, and gives you a full audit trail through a React dashboard.

---

## The Problem

Standard webhook delivery is fragile:

- If your destination service is down when a webhook arrives, the event is lost.
- Network timeouts from senders often cause the same event to be delivered twice.
- There is no centralized place to inspect payloads, check delivery status, or manually retry a failed event.

HookRelay solves all three by decoupling ingestion from delivery.

---

## Key Features

- **Instant ingestion** — Accepts webhook POSTs, persists to PostgreSQL, returns HTTP 201 immediately.
- **Automatic delivery** — Background Celery workers deliver events to all configured destinations.
- **Exponential backoff retries** — Failed deliveries are retried up to 5 times with delays of 10s, 40s, 160s, 640s, and 3600s.
- **Idempotency** — Duplicate events (matched by `source` + `external_event_id`) are detected and not reprocessed.
- **HMAC-SHA256 signatures** — Each delivery includes a signature header so destinations can verify the payload.
- **SSRF protection** — Destinations pointing at private IPs, localhost, or cloud metadata endpoints are blocked at both creation and delivery time.
- **Event replay** — Replay any stored event to all active destinations with one click.
- **Full audit trail** — Every delivery attempt is recorded with HTTP status, response body, duration, and error message.
- **React dashboard** — View events, manage destinations, inspect deliveries, and trigger replays.

---

## Architecture

```mermaid
graph TB
    Sender["External Service\n(Stripe / GitHub / etc.)"]
    API["FastAPI\n:8000"]
    PG[(PostgreSQL)]
    Redis[(Redis)]
    Worker["Celery Worker"]
    Dest["Destination\nEndpoints"]
    UI["React Dashboard\n:5173"]

    Sender -->|"POST /webhooks/{source}"| API
    API -->|"persist event + deliveries"| PG
    API -->|"enqueue task"| Redis
    Redis -->|"task"| Worker
    Worker -->|"read delivery"| PG
    Worker -->|"POST payload"| Dest
    Worker -->|"record attempt"| PG
    UI -->|"REST API calls"| API
    API -->|"query"| PG
```

---

## Webhook Lifecycle

```mermaid
sequenceDiagram
    participant S as Sender
    participant A as FastAPI
    participant DB as PostgreSQL
    participant Q as Redis
    participant W as Celery Worker
    participant D as Destination

    S->>A: POST /webhooks/stripe {"type": "payment.succeeded"}
    A->>DB: INSERT webhook_event (status=received)
    A->>DB: INSERT delivery for each active destination (status=pending)
    A->>Q: dispatch_deliveries.delay(event_id)
    A-->>S: 201 Created

    Q->>W: execute dispatch_deliveries
    W->>DB: query pending deliveries
    W->>Q: deliver_webhook.delay(delivery_id)

    Q->>W: execute deliver_webhook
    W->>DB: set delivery.status = processing
    W->>D: POST payload + X-HookRelay-Signature
    D-->>W: 200 OK
    W->>DB: set delivery.status = delivered, record DeliveryAttempt

    Note over W,DB: On failure (5xx / timeout)
    W->>DB: record failed DeliveryAttempt
    W->>Q: deliver_webhook.delay(delivery_id, countdown=backoff)
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend API | Python 3.12, FastAPI 0.162 |
| Database | PostgreSQL 17, SQLAlchemy 2.1, Alembic |
| Background jobs | Celery 5.7, Redis 7 |
| Auth | JWT (python-jose), bcrypt (passlib) |
| HTTP client | httpx |
| Frontend | React 18, TypeScript, Vite 8, Tailwind CSS v4 |
| Containerization | Docker, Docker Compose |

---

## Project Structure

```
HookRelay/
├── backend/
│   ├── alembic/            # Database migration scripts
│   │   └── versions/
│   ├── app/
│   │   ├── api/            # FastAPI route handlers
│   │   │   ├── auth.py
│   │   │   ├── dashboard.py
│   │   │   ├── deliveries.py
│   │   │   ├── destinations.py
│   │   │   └── webhooks.py
│   │   ├── core/
│   │   │   ├── config.py   # Pydantic settings (reads .env)
│   │   │   └── security.py # JWT + bcrypt helpers
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   ├── services/       # Business logic
│   │   │   ├── delivery_service.py
│   │   │   ├── destination_service.py
│   │   │   └── webhook_service.py
│   │   ├── utils/
│   │   │   └── ssrf.py     # SSRF protection
│   │   ├── workers/
│   │   │   └── tasks.py    # Celery tasks
│   │   ├── database.py     # SQLAlchemy engine + session
│   │   └── main.py         # FastAPI app + CORS + routers
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_deliveries.py
│       ├── test_destinations.py
│       └── test_webhooks.py
├── frontend/
│   ├── src/
│   │   ├── components/     # Shared UI components
│   │   ├── lib/
│   │   │   ├── api.ts      # Axios instance + API functions
│   │   │   └── auth.ts     # Token helpers
│   │   ├── pages/          # Route-level page components
│   │   └── types/          # TypeScript interfaces
│   └── vite.config.ts
├── scripts/
│   └── migrate.sh          # Safe migration helper
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── pytest.ini
└── .env.example
```

---

## Prerequisites

- Docker Desktop (for PostgreSQL and Redis)
- Python 3.12+ and a virtual environment (for the backend)
- Node.js 20+ and npm (for the frontend)
- WSL/Ubuntu recommended on Windows

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/hookrelay.git
cd hookrelay
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set:
- `POSTGRES_PASSWORD` — a strong password
- `SECRET_KEY` — generate one with:
  ```bash
  python3 -c "import secrets; print(secrets.token_hex(32))"
  ```

### 3. Start infrastructure (PostgreSQL + Redis)

```bash
docker compose up postgres redis -d
```

Wait for both containers to be healthy:
```bash
docker compose ps
```

### 4. Set up the Python backend

```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows WSL: source .venv/bin/activate
pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
alembic upgrade head
```

Verify the state:
```bash
alembic current   # should show the head revision
```

### 6. Create your first user

```python
# Run from the project root with the venv activated
python3 -c "
from backend.app.database import SessionLocal
from backend.app.models.user import User
from backend.app.core.security import hash_password
db = SessionLocal()
db.add(User(username='admin', email='admin@example.com', hashed_password=hash_password('your-password'), is_active=True, is_admin=True))
db.commit()
print('User created.')
"
```

### 7. Start the backend

```bash
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

API is available at http://localhost:8000. Interactive docs at http://localhost:8000/docs.

### 8. Start the Celery worker

In a separate terminal (with the virtual environment activated):

```bash
celery -A backend.app.workers.tasks.celery_app worker --loglevel=info
```

### 9. Set up and start the frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard is available at http://localhost:5173.

---

## Normal startup (after initial setup)

```bash
# 1. Start infrastructure
docker compose up postgres redis -d

# 2. Activate Python environment (from project root)
source .venv/bin/activate

# 3. Apply any pending migrations
alembic upgrade head

# 4. Start the backend (terminal 1)
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# 5. Start the Celery worker (terminal 2)
celery -A backend.app.workers.tasks.celery_app worker --loglevel=info

# 6. Start the frontend (terminal 3)
cd frontend && npm run dev
```

---

## Docker Compose (full stack)

To run the API and worker in Docker alongside the infrastructure:

```bash
docker compose up --build -d
```

Stop all services:
```bash
docker compose down
```

**Warning:** `docker compose down -v` deletes all persistent data volumes. Do not run this on a development database with real data.

---

## Sending a Webhook

```bash
curl -X POST http://localhost:8000/webhooks/stripe \
  -H "Content-Type: application/json" \
  -d '{"id": "evt_123", "type": "payment.succeeded", "amount": 4200}'
```

Response:
```json
{
  "id": 1,
  "source": "stripe",
  "event_type": "payment.succeeded",
  "status": "received",
  "message": "Webhook received and queued for delivery"
}
```

---

## API Documentation

| URL | Description |
|---|---|
| http://localhost:8000/docs | Swagger UI (interactive) |
| http://localhost:8000/redoc | ReDoc (readable) |
| http://localhost:8000/health | Liveness check |
| http://localhost:8000/readiness | Readiness check (DB connectivity) |

---

## Running Tests

```bash
source .venv/bin/activate

# Run all 47 tests
pytest backend/tests/ -v

# Run a specific file
pytest backend/tests/test_deliveries.py -v
```

The test suite uses an in-memory SQLite database — it never touches the development PostgreSQL database. Celery tasks are mocked so no Redis connection is required.

---

## Security Considerations

### What is protected

- **SSRF protection** — Destinations are checked at both creation and delivery time. DNS resolution is used (not just string matching) to block destinations that resolve to private IPs (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopback (127.0.0.1, ::1), link-local (169.254.0.0/16), and cloud metadata endpoints.
- **Redirect blocking** — The HTTP delivery client does not follow redirects (`follow_redirects=False`), preventing SSRF bypass via open redirect chains.
- **HMAC-SHA256 signatures** — Each delivery includes an `X-HookRelay-Signature` header so destinations can verify payload authenticity.
- **JWT authentication** — All management API endpoints require a valid Bearer token.
- **bcrypt password hashing** — Passwords are never stored in plaintext.
- **Input validation** — All request bodies are validated by Pydantic before processing.

### Known limitations

- **JWT in localStorage** — The React frontend stores tokens in localStorage, which is accessible by JavaScript. A production deployment should use HttpOnly cookies with CSRF protection.
- **No rate limiting** — The webhook ingestion endpoint has no request rate limiting. A production deployment should add this at the reverse proxy or API layer.
- **No multi-tenancy** — All users see all events and destinations. There is no per-user data isolation.

---

## Current Limitations

- No authentication on webhook ingestion endpoints (by design — senders typically cannot include auth headers).
- No real-time dashboard updates (requires a manual page refresh to see new data).
- Destination signing secrets are auto-generated and not visible in the dashboard UI.

---

## Future Improvements

- HttpOnly cookie auth with CSRF protection.
- Rate limiting on ingestion endpoints.
- WebSocket or SSE for real-time dashboard updates.
- Per-destination retry policy configuration.
- Webhook signature verification on ingestion.
- Multi-tenancy with per-user resource isolation.
- Alerting when a destination consistently fails.
