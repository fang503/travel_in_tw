from datetime import datetime

from pydantic import BaseModel, Field


class EmailMessageRead(BaseModel):
    id: int
    email_account_id: int
    message_id: str
    thread_id: str | None
    from_address: str
    from_name: str | None
    to_addresses: list
    cc_addresses: list | None
    subject: str
    body_text: str | None
    body_html: str | None
    received_at: datetime
    source_platform: str | None
    processing_status: str
    processing_result: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class EmailMessageListRead(BaseModel):
    id: int
    email_account_id: int
    message_id: str
    from_address: str
    from_name: str | None
    subject: str
    received_at: datetime
    source_platform: str | None
    processing_status: str

    model_config = {"from_attributes": True}


class EmailMessagePageRead(BaseModel):
    items: list[EmailMessageListRead]
    total: int
    page: int
    page_size: int
    total_pages: int
