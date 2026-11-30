from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, func

from backend.app.database import Base


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    url = Column(String(2048), nullable=False)
    description = Column(Text, nullable=True)

    # HMAC-SHA256 signing secret for outgoing requests.
    # Stored in plaintext here (it's a symmetric secret we generate, not a user password).
    # It is NEVER returned in API responses — only used when signing deliveries.
    signing_secret = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False, index=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
