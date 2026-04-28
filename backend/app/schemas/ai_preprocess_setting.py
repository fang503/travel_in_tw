from datetime import datetime

from pydantic import BaseModel, Field


class AiPreprocessSettingUpdate(BaseModel):
    enabled: bool = False
    provider: str = Field(default="openai", min_length=1, max_length=32)
    model: str = Field(default="gpt-5.4", min_length=1, max_length=64)
    api_key: str | None = None
    base_url: str | None = None
    timeout_seconds: int = Field(default=90, ge=10, le=600)
    skill_path: str | None = None


class AiPreprocessSettingRead(BaseModel):
    id: int
    enabled: bool
    provider: str
    model: str
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    skill_path: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
