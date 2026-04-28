from datetime import datetime

from pydantic import BaseModel, Field


class PlatformAccountCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    source_platform: str
    import_dir: str
    template_version: str = "v1"
    sync_interval_minutes: int = Field(default=240, ge=15, le=1440)
    is_active: bool = True


class PlatformAccountUpdate(PlatformAccountCreate):
    pass


class PlatformAccountRead(PlatformAccountCreate):
    id: int
    last_synced_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
