"""Configuración de pruebas: BD y uploads temporales, credenciales de prueba."""

import os
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp(prefix="nexvora-test-"))
os.environ.update(
    ENV="development",
    ADMIN_USER="admin",
    ADMIN_PASSWORD="clave-de-prueba-123",
    JWT_SECRET="s" * 48,
    DATABASE_URL=f"sqlite:///{_tmp / 'test.db'}",
    UPLOAD_DIR=str(_tmp / "uploads"),
    TRUST_PROXY_HEADERS="false",
    LOGIN_MAX_INTENTOS="5",
    QUOTE_RATE_POR_MIN="1000",
    SCHEDULER_ENABLED="false",
    BUILD_ON_START="false",
    REDIS_URL="",
    TELEGRAM_BOT_TOKEN="",
    TELEGRAM_CHAT_ID="",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.security import CSRF_COOKIE, login_guard, public_limiter  # noqa: E402

USUARIO, PASSWORD = "admin", "clave-de-prueba-123"


@pytest.fixture(scope="session")
def _app():
    import seed

    seed.run()
    return app


@pytest.fixture
def client(_app):
    login_guard.reset()
    public_limiter.reset()
    with TestClient(_app) as c:
        yield c


@pytest.fixture
def admin(client, telegram_falso):
    """Cliente con sesión iniciada; devuelve (client, cabeceras con CSRF)."""
    r = client.post("/api/auth/login", json={"usuario": USUARIO, "password": PASSWORD})
    assert r.status_code == 200, r.text
    csrf = client.cookies.get(CSRF_COOKIE)
    assert csrf
    telegram_falso.clear()  # fuera el aviso de "IP nueva" del propio inicio de sesión
    return client, {"X-CSRF-Token": csrf}


@pytest.fixture(autouse=True)
def telegram_falso(monkeypatch):
    """Telegram nunca se llama de verdad en las pruebas: se guardan los textos "enviados"."""
    from app import telegram

    enviados: list[str] = []
    monkeypatch.setattr(telegram, "enviar_telegram", lambda texto: enviados.append(texto) or True)

    def _prohibido(*a, **k):
        raise AssertionError("las pruebas no deben llamar a la API real de Telegram")

    monkeypatch.setattr(telegram.httpx, "post", _prohibido)
    return enviados
