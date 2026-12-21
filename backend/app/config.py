from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # backend/.env tiene prioridad sobre el .env de la raíz del repo (ambos ignorados por git).
        env_file=(ROOT_DIR / ".env", BACKEND_DIR / ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    # development | production
    ENV: str = "development"

    ADMIN_USER: str = "admin"
    # Puede ser un hash bcrypt ($2b$...) o texto plano (se hashea al arrancar; solo en desarrollo).
    ADMIN_PASSWORD: str = ""
    JWT_SECRET: str = ""
    JWT_EXPIRE_HOURS: int = 8
    COOKIE_SECURE: bool = False

    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = ""
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    # Recordatorio diario de citas (APScheduler dentro del backend). Con varios workers, activarlo en uno solo.
    SCHEDULER_ENABLED: bool = True
    RECORDATORIO_HORA: int = 7

    DATABASE_URL: str = f"sqlite:///{BACKEND_DIR / 'data' / 'nexvora.db'}"
    UPLOAD_DIR: Path = BACKEND_DIR / "uploads"
    MAX_UPLOAD_MB: int = 5
    CORS_ORIGINS: str = "http://localhost:5173"

    # Detrás de Cloudflare Tunnel: true para tomar la IP real de CF-Connecting-IP / X-Forwarded-For.
    TRUST_PROXY_HEADERS: bool = False
    # Fuerza bruta en el login: N fallos en VENTANA minutos por IP → bloqueo de BLOQUEO minutos.
    LOGIN_MAX_INTENTOS: int = 5
    LOGIN_VENTANA_MIN: int = 15
    LOGIN_BLOQUEO_MIN: int = 15
    # Límite de cotizaciones públicas por IP y minuto.
    QUOTE_RATE_POR_MIN: int = 30
    # Chat IA: mensajes por IP en la ventana, tope de mensajes por conversación y timeout de OpenRouter.
    CHAT_RATE_MAX: int = 20
    CHAT_RATE_VENTANA_MIN: int = 10
    CHAT_MAX_MENSAJES: int = 40
    CHAT_TIMEOUT_SEG: int = 40
    # Antiabuso: conversaciones nuevas (bienvenidas) por IP en la ventana.
    CHAT_CONV_MAX: int = 3
    CHAT_CONV_VENTANA_MIN: int = 10
    # Redis opcional (rate limit + caché del prompt). Vacío = todo en memoria, como antes.
    REDIS_URL: str = ""
    PROMPT_CACHE_SEG: int = 120

    @property
    def is_production(self) -> bool:
        return self.ENV.strip().lower() == "production"

    @property
    def cookie_secure(self) -> bool:
        return self.COOKIE_SECURE or self.is_production

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip() and o.strip() != "*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
