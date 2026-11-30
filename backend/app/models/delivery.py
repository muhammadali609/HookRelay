from sqlalchemy import (
    Column, DateTime, ForeignKey, Index, Integer, String, Text, func
)
from sqlalchemy.orm import relationship

from backend.app.database import Base


class Delivery(Base):
    """Tracks one delivery of one event to one destination.
    Each Delivery has many DeliveryAttempts (one per retry).
    """
    __tablename__ = "deliveries"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("webhook_events.id", ondelete="CASCADE"), nullable=False, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False, index=True)

    # pending → processing → delivered | failed | retrying
    status = Column(String(50), default="pending", nullable=False, index=True)
    attempt_count = Column(Integer, default=0, nullable=False)

    # HTTP response from the last attempt
    response_status_code = Column(Integer, nullable=True)
    # Stored as a capped excerpt to avoid bloating the database
    response_body = Column(String(1000), nullable=True)
    error_message = Column(Text, nullable=True)

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_ms = Column(Integer, nullable=True)

    next_retry_at = Column(DateTime(timezone=True), nullable=True, index=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships for convenient access when loading delivery details
    event = relationship("WebhookEvent", backref="deliveries")
    destination = relationship("Destination", backref="deliveries")
    attempts = relationship("DeliveryAttempt", back_populates="delivery", order_by="DeliveryAttempt.attempted_at")

    __table_args__ = (
        Index("ix_deliveries_status_next_retry", "status", "next_retry_at"),
    )


class DeliveryAttempt(Base):
    """Records every individual HTTP attempt for a delivery."""
    __tablename__ = "delivery_attempts"

    id = Column(Integer, primary_key=True, index=True)
    delivery_id = Column(Integer, ForeignKey("deliveries.id", ondelete="CASCADE"), nullable=False, index=True)

    attempt_number = Column(Integer, nullable=False)
    response_status_code = Column(Integer, nullable=True)
    response_body = Column(String(1000), nullable=True)
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    attempted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    delivery = relationship("Delivery", back_populates="attempts")
