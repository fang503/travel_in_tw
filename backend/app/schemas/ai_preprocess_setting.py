from datetime import datetime

from pydantic import BaseModel, Field


class AiPreprocessSettingUpdate(BaseModel):
    enabled: bool = False
    order_enabled: bool | None = None
    email_enabled: bool | None = None
    provider: str = Field(default="openai", min_length=1, max_length=32)
    model: str = Field(default="gpt-4o", min_length=1, max_length=64)
    api_key: str | None = None
    base_url: str | None = None
    timeout_seconds: int = Field(default=300, ge=10, le=600)
    skill_path: str | None = None


class AiProviderConfigRead(BaseModel):
    provider: str
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class AiPreprocessSettingRead(BaseModel):
    id: int
    enabled: bool
    order_enabled: bool
    email_enabled: bool
    provider: str
    model: str
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    skill_path: str
    provider_configs: dict[str, AiProviderConfigRead] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AiModelOptionCreate(BaseModel):
    provider: str = Field(min_length=1, max_length=32)
    model_id: str = Field(min_length=1, max_length=128)
    display_name: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=255)
    is_enabled: bool = True
    sort_order: int = Field(default=100, ge=0, le=10000)


class AiModelOptionUpdate(BaseModel):
    provider: str | None = Field(default=None, min_length=1, max_length=32)
    model_id: str | None = Field(default=None, min_length=1, max_length=128)
    display_name: str | None = Field(default=None, min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=255)
    is_enabled: bool | None = None
    sort_order: int | None = Field(default=None, ge=0, le=10000)


class AiModelOptionRead(BaseModel):
    id: int
    provider: str
    model_id: str
    display_name: str
    description: str | None
    is_enabled: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
