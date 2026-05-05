from datetime import datetime

from pydantic import BaseModel


class ImportExceptionStatusUpdate(BaseModel):
    status: str
    note: str | None = None


class ImportExceptionRead(BaseModel):
    id: int
    batch_id: int
    platform_account_id: int
    exception_type: str
    severity: str
    message: str
    row_number: int | None
    raw_payload: dict
    status: str
    resolution_note: str | None = None
    resolved_by: str | None = None
    resolved_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
