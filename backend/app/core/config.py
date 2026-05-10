from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_AI_PREPROCESS_SKILL_PATH = (
    Path(__file__).resolve().parents[1] / "skills" / "import_preprocess_openai_skill.md"
)


class Settings(BaseSettings):
    app_name: str = "Travel Order MVP"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./travel_orders.db"
    environment: str = "development"
    scheduler_poll_minutes: int = 5
    default_sync_interval_minutes: int = 240
    cors_origins: str = "http://localhost:5173"
    cors_origin_regex: str = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
    session_ttl_hours: int = 12
    log_level: str = "INFO"
    log_format: str = "text"
    log_dir: str = "./logs"
    log_rotate_mb: int = 20
    log_backup_count: int = 10
    access_log_enabled: bool = True
    import_upload_dir: str = "./data/import-uploads"
    ai_preprocess_enabled: bool = False
    ai_preprocess_provider: str = "openai"
    ai_preprocess_model: str = "gpt-4o"
    ai_preprocess_api_key: str | None = None
    ai_preprocess_base_url: str | None = None
    ai_preprocess_timeout_seconds: int = 300
    ai_preprocess_skill_path: str = str(DEFAULT_AI_PREPROCESS_SKILL_PATH)
    ai_preprocess_preview_rows: int = 12
    ai_preprocess_preview_columns: int = 16
    initial_admin_username: str = "admin"
    initial_admin_password: str = "admin123456"
    initial_admin_full_name: str = "系统管理员"
    email_encryption_key: str | None = None
    email_sync_poll_minutes: int = 5
    email_default_sync_interval_minutes: int = 30
    email_auto_apply_confidence_threshold: float = 0.85
    email_reminder_days_before: int = 3
    email_reminder_enabled: bool = False
    email_max_retry_count: int = 3

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
