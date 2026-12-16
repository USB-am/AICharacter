from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    log_json: bool = True

    database_url: str = "postgresql+asyncpg://companion:changeme@db:5432/companion"
    redis_url: str = "redis://redis:6379/0"
    chroma_host: str = "chroma"
    chroma_port: int = 8000

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.8
    openai_max_tokens: int = 1500
    openai_timeout_seconds: int = 30

    daily_token_limit: int = 500000
    monthly_token_limit: int = 5000000

    news_rss_feeds: str = ""
    news_fetch_interval_minutes: int = 60
    news_max_items: int = 50

    mood_decay_halflife_hours: float = 4
    mood_sleep_threshold_minutes: int = 30
    mood_passive_update_interval_seconds: int = 300

    summarize_threshold_messages: int = 30
    summarize_threshold_tokens: int = 8000
    summarize_keep_last_messages: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()
