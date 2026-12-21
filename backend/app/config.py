from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    ADMIN_USER: str = "admin"
    # Puede ser un hash bcrypt ($2b$...) o texto plano (se hashea al arrancar).
    ADMIN_PASSWORD: str = ""
    JWT_SECRET: str = ""
    JWT_EXPIRE_HOURS: int = 12
    COOKIE_SECURE: bool = False

    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = ""
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""

    DATABASE_URL: str = f"sqlite:///{BACKEND_DIR / 'data' / 'nexvora.db'}"
    UPLOAD_DIR: Path = BACKEND_DIR / "uploads"
    MAX_UPLOAD_MB: int = 5
    CORS_ORIGINS: str = "http://localhost:5173"


@lru_cache
def get_settings() -> Settings:
    return Settings()
