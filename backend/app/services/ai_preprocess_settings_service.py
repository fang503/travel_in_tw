from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import AiModelOption, AiPreprocessSetting, AiProviderConfig


AI_PROVIDER_BASE_URLS = {
    "openai": "https://api.openai.com/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "deepseek": "https://api.deepseek.com",
    "glm": "https://open.bigmodel.cn/api/paas/v4",
    "minimax": "https://api.minimax.io/v1",
    "qwen": "https://dashscope.aliyuncs.com/compatible-mode/v1",
}

DEFAULT_AI_MODEL_OPTIONS: list[dict[str, object]] = []


@dataclass
class AIImportRuntimeConfig:
    enabled: bool
    order_enabled: bool
    email_enabled: bool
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
        order_enabled=settings.ai_preprocess_enabled,
        email_enabled=settings.ai_preprocess_enabled,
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


def list_ai_provider_configs(db: Session) -> dict[str, AiProviderConfig]:
    configs = db.scalars(select(AiProviderConfig).order_by(AiProviderConfig.provider.asc())).all()
    return {config.provider: config for config in configs}


def ensure_ai_provider_config(
    db: Session,
    *,
    provider: str,
    api_key: str | None,
    base_url: str | None,
    timeout_seconds: int,
) -> AiProviderConfig:
    normalized_provider = normalize_ai_provider(provider)
    config = db.scalar(select(AiProviderConfig).where(AiProviderConfig.provider == normalized_provider))
    if config is None:
        config = AiProviderConfig(provider=normalized_provider)
    config.api_key = normalize_optional_string(api_key)
    config.base_url = normalize_optional_string(base_url)
    config.timeout_seconds = int(timeout_seconds or 300)
    db.add(config)
    return config


def serialize_ai_preprocess_setting(setting: AiPreprocessSetting, db: Session) -> dict:
    provider_configs = list_ai_provider_configs(db)
    current_provider = normalize_ai_provider(setting.provider)
    if current_provider not in provider_configs:
        provider_configs[current_provider] = AiProviderConfig(
            provider=current_provider,
            api_key=setting.api_key,
            base_url=setting.base_url,
            timeout_seconds=setting.timeout_seconds,
            created_at=setting.created_at,
            updated_at=setting.updated_at,
        )
    return {
        "id": setting.id,
        "enabled": setting.enabled,
        "order_enabled": setting.order_enabled,
        "email_enabled": setting.email_enabled,
        "provider": setting.provider,
        "model": setting.model,
        "api_key": setting.api_key,
        "base_url": setting.base_url,
        "timeout_seconds": setting.timeout_seconds,
        "skill_path": setting.skill_path,
        "provider_configs": {
            provider: {
                "provider": config.provider,
                "api_key": config.api_key,
                "base_url": config.base_url,
                "timeout_seconds": config.timeout_seconds,
                "updated_at": config.updated_at,
            }
            for provider, config in provider_configs.items()
        },
        "created_at": setting.created_at,
        "updated_at": setting.updated_at,
    }


def update_ai_preprocess_setting(db: Session, payload: dict) -> AiPreprocessSetting:
    setting = get_or_create_ai_preprocess_setting(db)
    legacy_enabled = bool(payload.get("enabled", setting.enabled))
    raw_order_enabled = payload.get("order_enabled")
    raw_email_enabled = payload.get("email_enabled")
    next_order_enabled = legacy_enabled if raw_order_enabled is None else bool(raw_order_enabled)
    next_email_enabled = legacy_enabled if raw_email_enabled is None else bool(raw_email_enabled)
    next_enabled = next_order_enabled or next_email_enabled
    next_provider = normalize_ai_provider(payload.get("provider") or setting.provider)
    next_model = str(payload.get("model") or setting.model).strip() or "gpt-4o"
    if next_enabled and not is_ai_model_option_enabled(db, next_provider, next_model):
        raise ValueError("Selected AI model is not enabled")
    setting.enabled = next_enabled
    setting.order_enabled = next_order_enabled
    setting.email_enabled = next_email_enabled
    setting.provider = next_provider
    setting.model = next_model
    setting.api_key = normalize_optional_string(payload.get("api_key"))
    setting.base_url = normalize_optional_string(payload.get("base_url"))
    setting.timeout_seconds = int(payload.get("timeout_seconds") or setting.timeout_seconds)
    setting.skill_path = normalize_optional_string(payload.get("skill_path")) or settings.ai_preprocess_skill_path
    ensure_ai_provider_config(
        db,
        provider=setting.provider,
        api_key=setting.api_key,
        base_url=setting.base_url,
        timeout_seconds=setting.timeout_seconds,
    )
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


def list_ai_model_options(db: Session, *, include_disabled: bool = False) -> list[AiModelOption]:
    statement = select(AiModelOption)
    if not include_disabled:
        statement = statement.where(AiModelOption.is_enabled.is_(True))
    statement = statement.order_by(AiModelOption.provider.asc(), AiModelOption.sort_order.asc(), AiModelOption.display_name.asc())
    return list(db.scalars(statement).all())


def is_ai_model_option_enabled(db: Session, provider: str | None, model_id: str | None) -> bool:
    normalized_provider = normalize_ai_provider(provider)
    normalized_model_id = str(model_id or "").strip()
    if not normalized_model_id:
        return False
    return db.scalar(
        select(AiModelOption.id).where(
            AiModelOption.provider == normalized_provider,
            AiModelOption.model_id == normalized_model_id,
            AiModelOption.is_enabled.is_(True),
        )
    ) is not None


def create_ai_model_option(db: Session, payload: dict) -> AiModelOption:
    provider = normalize_ai_provider(payload.get("provider"))
    model_id = str(payload.get("model_id") or "").strip()
    if not model_id:
        raise ValueError("模型 ID 不能为空")
    existing = db.scalar(
        select(AiModelOption).where(AiModelOption.provider == provider, AiModelOption.model_id == model_id)
    )
    if existing is not None:
        raise ValueError("该提供方下已存在相同模型 ID")
    sort_order = payload.get("sort_order")
    option = AiModelOption(
        provider=provider,
        model_id=model_id,
        display_name=str(payload.get("display_name") or model_id).strip(),
        description=normalize_optional_string(payload.get("description")),
        is_enabled=bool(payload.get("is_enabled", True)),
        sort_order=int(sort_order if sort_order is not None else 100),
    )
    db.add(option)
    db.commit()
    db.refresh(option)
    return option


def update_ai_model_option(db: Session, option_id: int, payload: dict) -> AiModelOption:
    option = db.get(AiModelOption, option_id)
    if option is None:
        raise ValueError("模型配置不存在")
    previous_provider = option.provider
    previous_model_id = option.model_id
    provider = normalize_ai_provider(payload.get("provider") or option.provider)
    model_id = str(payload.get("model_id") or option.model_id).strip()
    duplicate = db.scalar(
        select(AiModelOption).where(
            AiModelOption.provider == provider,
            AiModelOption.model_id == model_id,
            AiModelOption.id != option_id,
        )
    )
    if duplicate is not None:
        raise ValueError("该提供方下已存在相同模型 ID")
    option.provider = provider
    option.model_id = model_id
    if payload.get("display_name") is not None:
        option.display_name = str(payload.get("display_name") or model_id).strip()
    if "description" in payload:
        option.description = normalize_optional_string(payload.get("description"))
    if payload.get("is_enabled") is not None:
        option.is_enabled = bool(payload.get("is_enabled"))
    if payload.get("sort_order") is not None:
        option.sort_order = int(payload.get("sort_order"))
    db.add(option)
    if previous_provider != option.provider or previous_model_id != option.model_id:
        disable_ai_setting_for_model(db, previous_provider, previous_model_id)
    if not option.is_enabled:
        disable_ai_setting_for_model(db, option.provider, option.model_id)
    db.commit()
    db.refresh(option)
    return option


def delete_ai_model_option(db: Session, option_id: int) -> None:
    option = db.get(AiModelOption, option_id)
    if option is None:
        raise ValueError("模型配置不存在")
    disable_ai_setting_for_model(db, option.provider, option.model_id)
    db.delete(option)
    db.commit()


def disable_ai_setting_for_model(db: Session, provider: str | None, model_id: str | None) -> None:
    setting = db.get(AiPreprocessSetting, 1)
    if setting is None or not (setting.enabled or setting.order_enabled or setting.email_enabled):
        return
    if normalize_ai_provider(setting.provider) != normalize_ai_provider(provider):
        return
    if str(setting.model or "").strip() != str(model_id or "").strip():
        return
    setting.enabled = False
    setting.order_enabled = False
    setting.email_enabled = False
    db.add(setting)


def get_effective_ai_runtime_config(db: Session | None = None) -> AIImportRuntimeConfig:
    if db is None:
        enabled = settings.ai_preprocess_enabled
        return AIImportRuntimeConfig(
            enabled=enabled,
            order_enabled=enabled,
            email_enabled=enabled,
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
    model_enabled = is_ai_model_option_enabled(db, setting.provider, setting.model)
    runtime_order_enabled = bool(setting.order_enabled) and model_enabled
    runtime_email_enabled = bool(setting.email_enabled) and model_enabled
    return AIImportRuntimeConfig(
        enabled=runtime_order_enabled or runtime_email_enabled,
        order_enabled=runtime_order_enabled,
        email_enabled=runtime_email_enabled,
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


def normalize_ai_provider(value: str | None) -> str:
    return (str(value or "").strip().lower() or "openai")


def resolve_ai_base_url(provider: str | None, base_url: str | None) -> str | None:
    return normalize_optional_string(base_url) or AI_PROVIDER_BASE_URLS.get(normalize_ai_provider(provider))
