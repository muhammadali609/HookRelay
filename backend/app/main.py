from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings

app = FastAPI(
    title="HookRelay",
    description="A reliable webhook management and delivery platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all API routers
from backend.app.api import auth, dashboard, deliveries, destinations, webhooks

app.include_router(auth.router)
app.include_router(webhooks.router)
app.include_router(destinations.router)
app.include_router(deliveries.router)
app.include_router(dashboard.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Basic liveness check — returns 200 when the API process is running."""
    return {"status": "healthy", "message": "HookRelay API is running"}


@app.get("/readiness", tags=["Health"])
def readiness_check():
    """
    Readiness check — verifies database connectivity.
    Returns 200 only when the database is reachable.
    """
    from sqlalchemy import text
    from backend.app.database import engine

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as exc:
        db_status = f"error: {type(exc).__name__}"

    return {
        "status": "ready" if db_status == "ok" else "not_ready",
        "database": db_status,
    }
