from datetime import datetime

from pydantic import BaseModel


class TaskRunRead(BaseModel):
    id: int
    platform_account_id: int | None
    trigger_mode: str
    status: str
    files_scanned: int
    created_orders: int
    updated_orders: int
    exception_count: int
    message: str | None
    started_at: datetime
    finished_at: datetime | None

    model_config = {"from_attributes": True}


class SyncJobRunRequest(BaseModel):
    platform_account_id: int
    trigger_mode: str = "manual"


class SyncFileRunRequest(BaseModel):
    platform_account_id: int
    file_name: str
    file_path: str | None = None
    trigger_mode: str = "manual"


class SyncJobRunResponse(BaseModel):
    task_run_id: int
    files_scanned: int
    created_orders: int
    updated_orders: int
    exception_count: int
    status: str
    message: str | None
