from datetime import datetime

from pydantic import BaseModel, Field


class EmailConnectionTestRequest(BaseModel):
    imap_host: str = Field(default="imap.gmail.com", max_length=255)
    imap_port: int = Field(default=993, ge=1, le=65535)
    imap_username: str = Field(min_length=1, max_length=255)
    imap_password: str = Field(min_length=1)
    smtp_host: str = Field(default="smtp.gmail.com", max_length=255)
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str = Field(min_length=1, max_length=255)
    smtp_password: str = Field(min_length=1)


class EmailAccountCreate(BaseModel):
    email_address: str = Field(min_length=1, max_length=255)
    display_name: str = Field(min_length=1, max_length=100)
    provider: str = Field(default="gmail", max_length=32)
    imap_host: str = Field(default="imap.gmail.com", max_length=255)
    imap_port: int = Field(default=993, ge=1, le=65535)
    imap_username: str = Field(min_length=1, max_length=255)
    imap_password: str = Field(min_length=1)
    smtp_host: str = Field(default="smtp.gmail.com", max_length=255)
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str = Field(min_length=1, max_length=255)
    smtp_password: str = Field(min_length=1)
    sync_enabled: bool = True
    sync_interval_minutes: int = Field(default=30, ge=5, le=1440)
    sync_folder: str = Field(default="INBOX", max_length=255)


class EmailAccountUpdate(BaseModel):
    email_address: str | None = Field(default=None, min_length=1, max_length=255)
    display_name: str | None = Field(default=None, min_length=1, max_length=100)
    provider: str | None = Field(default=None, max_length=32)
    imap_host: str | None = Field(default=None, max_length=255)
    imap_port: int | None = Field(default=None, ge=1, le=65535)
    imap_username: str | None = Field(default=None, min_length=1, max_length=255)
    imap_password: str | None = None
    smtp_host: str | None = Field(default=None, max_length=255)
    smtp_port: int | None = Field(default=None, ge=1, le=65535)
    smtp_username: str | None = Field(default=None, min_length=1, max_length=255)
    smtp_password: str | None = None
    sync_enabled: bool | None = None
    sync_interval_minutes: int | None = Field(default=None, ge=5, le=1440)
    sync_folder: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None


class EmailAccountRead(BaseModel):
    id: int
    email_address: str
    display_name: str
    provider: str
    imap_host: str
    imap_port: int
    imap_username: str
    smtp_host: str
    smtp_port: int
    smtp_username: str
    sync_enabled: bool
    sync_interval_minutes: int
    sync_folder: str
    last_synced_uid: str | None
    last_synced_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmailConnectionTestResult(BaseModel):
    imap_ok: bool
    imap_error: str | None = None
    smtp_ok: bool
    smtp_error: str | None = None
