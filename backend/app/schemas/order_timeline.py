from datetime import datetime

from pydantic import BaseModel


class OrderTimelineItem(BaseModel):
    occurred_at: datetime
    source: str
    event_type: str
    title: str
    summary: str | None = None
    payload: dict = {}


class OrderTimelineResponse(BaseModel):
    order_id: int
    platform_order_id: str
    items: list[OrderTimelineItem]
