from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "ResaleAI AI Service"
    api_prefix: str = "/api/ai"
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://localhost:3000",
    ]

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "resale_ai"

    anthropic_api_key: str = ""
    anthropic_vision_model: str = "claude-haiku-4-5"
    anthropic_copy_model: str = "claude-sonnet-4-6"

    fal_key: str = ""

    size_ai_base_url: str | None = None
    size_ai_api_key: str | None = None
    size_ai_station_id: str = "station-01"

    max_image_bytes: int = 10 * 1024 * 1024
    ai_request_timeout_seconds: float = 180.0

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [part.strip() for part in value.split(",") if part.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
