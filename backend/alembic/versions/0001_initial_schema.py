"""initial schema

Revision ID: a1b2c3d4e5f6
Revises:
Create Date: 2024-01-01 00:00:00.000000

Covers all five application tables:
  users, destinations, webhook_events, deliveries, delivery_attempts

Each table is created only if it does not already exist, so this migration is
safe to run against a database that already has some tables (e.g. webhook_events
was created manually before Alembic was set up).
"""

from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = None
branch_labels = None
depends_on = None


def _existing_tables() -> set:
    """Return table names already in the public schema."""
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return set(inspector.get_table_names(schema="public"))


def upgrade() -> None:
    existing = _existing_tables()

    if "users" not in existing:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("username", sa.String(length=100), nullable=False),
            sa.Column("email", sa.String(length=255), nullable=False),
            sa.Column("hashed_password", sa.String(length=255), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("username"),
            sa.UniqueConstraint("email"),
        )
        op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
        op.create_index(op.f("ix_users_username"), "users", ["username"], unique=True)
        op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    if "destinations" not in existing:
        op.create_table(
            "destinations",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("name", sa.String(length=255), nullable=False),
            sa.Column("url", sa.String(length=2048), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("signing_secret", sa.String(length=255), nullable=True),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_destinations_id"), "destinations", ["id"], unique=False)
        op.create_index(op.f("ix_destinations_is_active"), "destinations", ["is_active"], unique=False)

    if "webhook_events" not in existing:
        op.create_table(
            "webhook_events",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("source", sa.String(length=100), nullable=False),
            sa.Column("external_event_id", sa.String(length=255), nullable=True),
            sa.Column("event_type", sa.String(length=255), nullable=False),
            sa.Column("payload", sa.JSON(), nullable=False),
            sa.Column("status", sa.String(length=50), nullable=False, server_default=sa.text("'received'")),
            sa.Column("received_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("source", "external_event_id", name="uq_source_external_event_id"),
        )
        op.create_index(op.f("ix_webhook_events_id"), "webhook_events", ["id"], unique=False)
        op.create_index(op.f("ix_webhook_events_source"), "webhook_events", ["source"], unique=False)
        op.create_index(op.f("ix_webhook_events_event_type"), "webhook_events", ["event_type"], unique=False)
        op.create_index(op.f("ix_webhook_events_status"), "webhook_events", ["status"], unique=False)
        op.create_index(op.f("ix_webhook_events_received_at"), "webhook_events", ["received_at"], unique=False)
        op.create_index("ix_webhook_events_source_status", "webhook_events", ["source", "status"], unique=False)

    if "deliveries" not in existing:
        op.create_table(
            "deliveries",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("event_id", sa.Integer(), nullable=False),
            sa.Column("destination_id", sa.Integer(), nullable=False),
            sa.Column("status", sa.String(length=50), nullable=False, server_default=sa.text("'pending'")),
            sa.Column("attempt_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("response_status_code", sa.Integer(), nullable=True),
            sa.Column("response_body", sa.String(length=1000), nullable=True),
            sa.Column("error_message", sa.Text(), nullable=True),
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("duration_ms", sa.Integer(), nullable=True),
            sa.Column("next_retry_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(["event_id"], ["webhook_events.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["destination_id"], ["destinations.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_deliveries_id"), "deliveries", ["id"], unique=False)
        op.create_index(op.f("ix_deliveries_event_id"), "deliveries", ["event_id"], unique=False)
        op.create_index(op.f("ix_deliveries_destination_id"), "deliveries", ["destination_id"], unique=False)
        op.create_index(op.f("ix_deliveries_status"), "deliveries", ["status"], unique=False)
        op.create_index(op.f("ix_deliveries_next_retry_at"), "deliveries", ["next_retry_at"], unique=False)
        op.create_index("ix_deliveries_status_next_retry", "deliveries", ["status", "next_retry_at"], unique=False)

    if "delivery_attempts" not in existing:
        op.create_table(
            "delivery_attempts",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("delivery_id", sa.Integer(), nullable=False),
            sa.Column("attempt_number", sa.Integer(), nullable=False),
            sa.Column("response_status_code", sa.Integer(), nullable=True),
            sa.Column("response_body", sa.String(length=1000), nullable=True),
            sa.Column("error_message", sa.Text(), nullable=True),
            sa.Column("duration_ms", sa.Integer(), nullable=True),
            sa.Column("attempted_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(["delivery_id"], ["deliveries.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_delivery_attempts_id"), "delivery_attempts", ["id"], unique=False)
        op.create_index(op.f("ix_delivery_attempts_delivery_id"), "delivery_attempts", ["delivery_id"], unique=False)


def downgrade() -> None:
    op.drop_table("delivery_attempts")
    op.drop_table("deliveries")
    op.drop_table("webhook_events")
    op.drop_table("destinations")
    op.drop_table("users")
