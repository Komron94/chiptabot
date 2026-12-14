from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = "postgresql+asyncpg://chiptabot:chiptabot@127.0.0.1:5432/chiptabot"
    bot_token: SecretStr | None = None
    telegram_webhook_secret: SecretStr | None = None
    session_secret: SecretStr | None = None
    qr_secret: SecretStr | None = None
    sandbox_enabled: bool = False
    sandbox_webhook_secret: SecretStr | None = None
    sandbox_staff_token: SecretStr | None = None
    sandbox_match_id: int | None = Field(default=None, gt=0)
    sandbox_gate: str = "A"
    hold_minutes: int = Field(default=10, ge=1, le=60)
    tickets_per_match: int = Field(default=4, ge=1, le=20)

    @field_validator(
        "bot_token", "telegram_webhook_secret", "session_secret", "qr_secret",
        "sandbox_webhook_secret", "sandbox_staff_token", "sandbox_match_id", mode="before",
    )
    @classmethod
    def blank_to_none(cls, value: object) -> object:
        return None if value == "" else value

    @field_validator("session_secret", "qr_secret", "sandbox_webhook_secret", "sandbox_staff_token")
    @classmethod
    def strong_secret(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and len(value.get_secret_value().encode()) < 32:
            raise ValueError("use at least 32 bytes")
        return value

    @field_validator("database_url")
    @classmethod
    def postgres_only(cls, value: str) -> str:
        if make_url(value).drivername != "postgresql+asyncpg":
            raise ValueError("expected a postgresql+asyncpg database URL")
        return value

    @model_validator(mode="after")
    def validate_sandbox(self) -> "Settings":
        if self.sandbox_enabled and self.app_env == "production":
            raise ValueError("sandbox payments cannot run in production")
        if self.sandbox_enabled and self.qr_secret is None:
            raise ValueError("QR_SECRET is required to enable sandbox payments")
        return self
