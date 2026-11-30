"""add missing webhook_events indexes and unique constraint

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2024-01-02 00:00:00.000000

The webhook_events table was created manually before Alembic was set up,
so it is missing the performance indexes and idempotency constraint that
the SQLAlchemy model defines. This migration adds them safely using
IF NOT EXISTS semantics.
"""

from alembic import op
import sqlalchemy as sa

revision = "b2c3d4e5f6a7"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def _existing_indexes(table: str) -> set:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return {idx["name"] for idx in inspector.get_indexes(table)}


def _existing_unique_constraints(table: str) -> set:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return {uc["name"] for uc in inspector.get_unique_constraints(table)}


def upgrade() -> None:
    existing_idx = _existing_indexes("webhook_events")
    existing_uc = _existing_unique_constraints("webhook_events")

    if "ix_webhook_events_source" not in existing_idx:
        op.create_index("ix_webhook_events_source", "webhook_events", ["source"], unique=False)

    if "ix_webhook_events_event_type" not in existing_idx:
        op.create_index("ix_webhook_events_event_type", "webhook_events", ["event_type"], unique=False)

    if "ix_webhook_events_status" not in existing_idx:
        op.create_index("ix_webhook_events_status", "webhook_events", ["status"], unique=False)

    if "ix_webhook_events_received_at" not in existing_idx:
        op.create_index("ix_webhook_events_received_at", "webhook_events", ["received_at"], unique=False)

    if "ix_webhook_events_source_status" not in existing_idx:
        op.create_index("ix_webhook_events_source_status", "webhook_events", ["source", "status"], unique=False)

    if "uq_source_external_event_id" not in existing_uc and "uq_source_external_event_id" not in existing_idx:
        # Only safe to add this if there are no duplicate (source, external_event_id) pairs.
        # In practice on a fresh DB this is always safe. On production, the DBA should verify first.
        op.create_index(
            "uq_source_external_event_id",
            "webhook_events",
            ["source", "external_event_id"],
            unique=True,
        )


def downgrade() -> None:
    op.drop_index("uq_source_external_event_id", table_name="webhook_events")
    op.drop_index("ix_webhook_events_source_status", table_name="webhook_events")
    op.drop_index("ix_webhook_events_received_at", table_name="webhook_events")
    op.drop_index("ix_webhook_events_status", table_name="webhook_events")
    op.drop_index("ix_webhook_events_event_type", table_name="webhook_events")
    op.drop_index("ix_webhook_events_source", table_name="webhook_events")
