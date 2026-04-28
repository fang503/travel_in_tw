from datetime import datetime

from pydantic import BaseModel


class ImportBatchRead(BaseModel):
    id: int
    platform_account_id: int
    file_name: str
    file_path: str
    file_fingerprint: str
    status: str
    success_count: int
    update_count: int
    exception_count: int
    raw_count: int
    error_message: str | None
    created_at: datetime
    processed_at: datetime | None

    model_config = {"from_attributes": True}
