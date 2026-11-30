from pydantic import BaseModel


class DashboardOverview(BaseModel):
    total_events: int
    events_today: int
    total_destinations: int
    active_destinations: int
    total_deliveries: int
    delivery_success_rate: float  # 0.0 to 100.0
    failed_deliveries: int
    pending_deliveries: int
