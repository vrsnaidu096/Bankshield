"""BANKSHIELD backend configuration."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "BANKSHIELD"
    app_env: str = "development"
    log_level: str = "INFO"

    # PostgreSQL is the durable system of record; SQLite fallback for local tests
    database_url: str = "sqlite:///./bankshield_local.db"
    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = "dev-secret-key-change-in-production"
    auth_enabled: bool = False
    default_demo_role: str = "admin"

    http_timeout_seconds: float = 8.0
    dns_timeout_seconds: float = 4.0
    max_response_bytes: int = 2_000_000

    rdap_enabled: bool = True
    dns_enabled: bool = True
    ct_enabled: bool = True
    celery_task_always_eager: bool = True

    alert_score_threshold: int = 50
    ruleset_version: str = "v1.0-mvp"


settings = Settings()
