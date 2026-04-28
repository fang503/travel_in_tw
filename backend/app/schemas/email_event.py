from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class EmailEventRead(BaseModel):
    id: int
    email_message_id: int
    order_id: int | None
    event_type: str
    event_source: str
    extracted_data: dict
    confidence: Decimal
    status: str
    review_note: str | None
    reviewed_by: str | None
    reviewed_at: datetime | None
    applied_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class EmailEventPageRead(BaseModel):
    items: list[EmailEventRead]
    total: int
    page: int
    page_size: int
    total_pages: int


class EmailEventReviewRequest(BaseModel):
    action: str = Field(pattern="^(apply|reject)$")
    note: str | None = None


class EmailEventMatchOrderRequest(BaseModel):
    order_id: int
