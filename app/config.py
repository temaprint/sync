from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Bot
    bot_token: str
    admin_ids: list[int] = []

    @field_validator("admin_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, v):
        if isinstance(v, str):
            return [int(x.strip()) for x in v.split(",") if x.strip()]
        if isinstance(v, int):
            return [v]
        return v

    # Database (overridden by docker-compose environment)
    database_url: str = "postgresql+asyncpg://syncbot:syncbot@db:5432/syncbot"

    # Redis (overridden by docker-compose environment)
    redis_url: str = "redis://redis:6379/0"

    # Webhook (optional, for production)
    webhook_url: str = ""
    webhook_path: str = "/webhook"

    # App
    app_port: int = 8000
    log_level: str = "INFO"
    debug: bool = False

    @property
    def use_webhook(self) -> bool:
        return bool(self.webhook_url)


settings = Settings()
