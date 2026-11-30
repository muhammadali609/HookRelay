from sqlalchemy import Column, Integer, String, JSON, DateTime, func

from backend.app.database import Base


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    # Unique internal ID for every received event
    id = Column(Integer, primary_key=True, index=True)

    # Service that sent the webhook, e.g. Stripe or GitHub
    source = Column(String(100), nullable=False)

    # Event ID provided by the external service
    external_event_id = Column(String(255), nullable=True)

    # Event type, e.g. payment.success
    event_type = Column(String(255), nullable=False)

    # Complete original webhook data
    payload = Column(JSON, nullable=False)

    # Current processing status
    status = Column(String(50), default="received", nullable=False)

    # Automatically records when the event was received
    received_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
