# service/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Production URL Shortener Service"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/urlshortener"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Change BASE_URL from "https://sho.rt" to "http://localhost:8000"
    BASE_URL: str = "http://localhost:8000"

    RATE_LIMIT_PER_MINUTE: int = 120
    DEFAULT_EXPIRY_DAYS: int = 90
    CACHE_TTL_SECONDS: int = 3600

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()