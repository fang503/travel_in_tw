from datetime import datetime

from pydantic import BaseModel, Field


class EmailOutboxCreate(BaseModel):
    email_account_id: int
    order_id: int | None = None
    to_address: str = Field(min_length=1, max_length=255)
    cc_addresses: list[str] | None = None
    subject: str = Field(min_length=1, max_length=500)
    body_text: str = Field(min_length=1)
    body_html: str | None = None
    email_type: str = Field(default="custom", max_length=64)
    status: str = Field(default="draft", pattern="^(draft|queued)$")
    scheduled_at: datetime | None = None


class EmailOutboxUpdate(BaseModel):
    to_address: str | None = Field(default=None, min_length=1, max_length=255)
    cc_addresses: list[str] | None = None
    subject: str | None = Field(default=None, min_length=1, max_length=500)
    body_text: str | None = Field(default=None, min_length=1)
    body_html: str | None = None
    scheduled_at: datetime | None = None


class EmailOutboxRead(BaseModel):
    id: int
    email_account_id: int
    order_id: int | None
    external_message_id: str | None
    to_address: str
    cc_addresses: list | None
    subject: str
    body_text: str
    body_html: str | None
    email_type: str
    status: str
    scheduled_at: datetime | None
    sent_at: datetime | None
    error_message: str | None
    retry_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmailOutboxPageRead(BaseModel):
    items: list[EmailOutboxRead]
    total: int
    page: int
    page_size: int
    total_pages: int


class GenerateRemindersRequest(BaseModel):
    email_account_id: int
    days_before: int = Field(default=3, ge=1, le=30)


class PreviewReminderRequest(BaseModel):
    order_id: int
    email_account_id: int


class PreviewReminderResponse(BaseModel):
    to_address: str
    subject: str
    body_text: str
