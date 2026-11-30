# Multi-stage Dockerfile for the HookRelay backend (API + Celery worker)
# Both the API and worker containers use this same image.

FROM python:3.12-slim AS base

WORKDIR /app

# Install system dependencies required by psycopg (PostgreSQL driver)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies first (improves layer caching)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY backend/ ./backend/
COPY alembic.ini ./

# Default command (overridden per service in docker-compose.yml)
CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
