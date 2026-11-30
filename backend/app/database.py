from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Import settings lazily to avoid circular import issues at module load time.
# The engine is created when this module is first imported, which is fine as
# long as the .env file is loaded before that happens (main.py loads it first).
from backend.app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verify connections before using them (handles stale connections)
    echo=False,          # Set True temporarily when debugging SQL queries
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
