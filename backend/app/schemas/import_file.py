from datetime import datetime

from pydantic import BaseModel


class ImportFileRead(BaseModel):
    file_name: str
    file_path: str
    size_bytes: int
    uploaded_at: datetime
    processed: bool
    fingerprint: str
    import_method: str = "directory_scan"
    batch_id: int | None = None
    batch_status: str | None = None
    processed_at: datetime | None = None
    exception_count: int = 0
    analysis_status: str | None = None
    analysis_summary: str | None = None
    analysis_detail: str | None = None
    normalized_file_name: str | None = None
    transformed: bool = False
