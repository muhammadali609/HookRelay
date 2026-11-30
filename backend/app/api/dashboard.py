from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.database import get_db
from backend.app.models.delivery import Delivery
from backend.app.models.destination import Destination
from backend.app.models.user import User
from backend.app.models.webhook_event import WebhookEvent
from backend.app.schemas.dashboard import DashboardOverview

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=DashboardOverview)
def get_overview(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    total_events = db.query(WebhookEvent).count()
    events_today = db.query(WebhookEvent).filter(WebhookEvent.received_at >= today_start).count()

    total_destinations = db.query(Destination).count()
    active_destinations = db.query(Destination).filter(Destination.is_active.is_(True)).count()

    total_deliveries = db.query(Delivery).count()
    delivered = db.query(Delivery).filter(Delivery.status == "delivered").count()
    failed = db.query(Delivery).filter(Delivery.status == "failed").count()
    pending = db.query(Delivery).filter(Delivery.status == "pending").count()
    success_rate = round(delivered / total_deliveries * 100, 1) if total_deliveries > 0 else 0.0

    return DashboardOverview(
        total_events=total_events,
        events_today=events_today,
        total_destinations=total_destinations,
        active_destinations=active_destinations,
        total_deliveries=total_deliveries,
        delivery_success_rate=success_rate,
        failed_deliveries=failed,
        pending_deliveries=pending,
    )
