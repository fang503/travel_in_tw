from datetime import datetime

from pydantic import BaseModel, Field


class AiUsageRecordRead(BaseModel):
    id: int
    feature: str
    operation_id: str
    attempt: int
    provider: str
    model: str
    status: str
    is_accepted: bool | None
    usage_available: bool
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    latency_ms: int | None
    error_type: str | None
    error_message: str | None
    request_ref_type: str | None
    request_ref_id: str | None
    input_summary: str | None
    output_summary: str | None
    metadata_json: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AiUsageMetric(BaseModel):
    total_calls: int = 0
    success_calls: int = 0
    failed_calls: int = 0
    accepted_calls: int = 0
    rejected_calls: int = 0
    usage_available_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    avg_latency_ms: float | None = None
    success_rate: float = 0
    accepted_rate: float = 0


class AiUsageGroupMetric(AiUsageMetric):
    key: str
    label: str | None = None


class AiUsageErrorMetric(BaseModel):
    error_type: str | None
    error_message: str | None
    count: int


class AiUsageSummaryResponse(AiUsageMetric):
    start_at: datetime | None = None
    end_at: datetime | None = None
    feature: str | None = None
    provider: str | None = None
    model: str | None = None
    by_feature: list[AiUsageGroupMetric] = Field(default_factory=list)
    by_model: list[AiUsageGroupMetric] = Field(default_factory=list)
    by_day: list[AiUsageGroupMetric] = Field(default_factory=list)
    top_errors: list[AiUsageErrorMetric] = Field(default_factory=list)
