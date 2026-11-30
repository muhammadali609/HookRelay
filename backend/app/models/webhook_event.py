from sqlalchemy import Column, DateTime, Index, Integer, String, JSON, func, UniqueConstraint

from backend.app.database import Base


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(100), nullable=False, index=True)
    external_event_id = Column(String(255), nullable=True)
    event_type = Column(String(255), nullable=False, index=True)
    payload = Column(JSON, nullable=False)
    status = Column(String(50), default="received", nullable=False, index=True)
    received_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    # Prevents duplicate events from the same source with the same external ID.
    # source alone is not enough — Stripe and GitHub could both use "evt_123".
    __table_args__ = (
        UniqueConstraint("source", "external_event_id", name="uq_source_external_event_id"),
        Index("ix_webhook_events_source_status", "source", "status"),
    )
