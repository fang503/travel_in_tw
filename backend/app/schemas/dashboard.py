from pydantic import BaseModel


class DashboardMetric(BaseModel):
    label: str
    value: int
    note: str
    tone: str = "default"


class DashboardOverviewResponse(BaseModel):
    metrics: list[DashboardMetric]
    active_platforms: int
    latest_run_at: str | None
    latest_run_message: str | None
    open_exceptions: int
    order_count: int
    batch_count: int
    recent_order_statuses: dict[str, int]
