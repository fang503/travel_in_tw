from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import AiPreprocessSetting


@dataclass
class AIImportRuntimeConfig:
    enabled: bool
    provider: str
    model: str
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    skill_path: str
    preview_rows: int
    preview_columns: int


def get_or_create_ai_preprocess_setting(db: Session) -> AiPreprocessSetting:
    setting = db.get(AiPreprocessSetting, 1)
    if setting is not None:
        return setting

    setting = AiPreprocessSetting(
        id=1,
        enabled=settings.ai_preprocess_enabled,
        provider=settings.ai_preprocess_provider,
        model=settings.ai_preprocess_model,
        api_key=settings.ai_preprocess_api_key,
        base_url=settings.ai_preprocess_base_url,
        timeout_seconds=settings.ai_preprocess_timeout_seconds,
        skill_path=settings.ai_preprocess_skill_path,
    )
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


def update_ai_preprocess_setting(db: Session, payload: dict) -> AiPreprocessSetting:
    setting = get_or_create_ai_preprocess_setting(db)
    setting.enabled = bool(payload.get("enabled", setting.enabled))
    setting.provider = str(payload.get("provider") or setting.provider).strip() or "openai"
    setting.model = str(payload.get("model") or setting.model).strip() or "gpt-5.4"
    setting.api_key = normalize_optional_string(payload.get("api_key"))
    setting.base_url = normalize_optional_string(payload.get("base_url"))
    setting.timeout_seconds = int(payload.get("timeout_seconds") or setting.timeout_seconds)
    setting.skill_path = normalize_optional_string(payload.get("skill_path")) or settings.ai_preprocess_skill_path
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


def get_effective_ai_runtime_config(db: Session | None = None) -> AIImportRuntimeConfig:
    if db is None:
        return AIImportRuntimeConfig(
            enabled=settings.ai_preprocess_enabled,
            provider=settings.ai_preprocess_provider,
            model=settings.ai_preprocess_model,
            api_key=settings.ai_preprocess_api_key,
            base_url=settings.ai_preprocess_base_url,
            timeout_seconds=settings.ai_preprocess_timeout_seconds,
            skill_path=settings.ai_preprocess_skill_path,
            preview_rows=settings.ai_preprocess_preview_rows,
            preview_columns=settings.ai_preprocess_preview_columns,
        )

    setting = get_or_create_ai_preprocess_setting(db)
    return AIImportRuntimeConfig(
        enabled=setting.enabled,
        provider=setting.provider,
        model=setting.model,
        api_key=setting.api_key,
        base_url=setting.base_url,
        timeout_seconds=setting.timeout_seconds,
        skill_path=setting.skill_path or settings.ai_preprocess_skill_path,
        preview_rows=settings.ai_preprocess_preview_rows,
        preview_columns=settings.ai_preprocess_preview_columns,
    )


def normalize_optional_string(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = str(value).strip()
    return normalized or None
