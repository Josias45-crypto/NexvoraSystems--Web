"""Avisos de seguridad del login por Telegram. Nunca incluyen la contraseña ni el usuario escrito."""

from datetime import datetime

from . import agenda, telegram
from .security import public_limiter

VENTANA_SEG = 15 * 60


def _avisar(tipo: str, titulo: str, ip: str, intentos: int) -> None:
    # Un aviso de cada tipo por IP cada 15 min (un acceso correcto no queda tapado por un bloqueo previo).
    if not public_limiter.hit(f"aviso:{tipo}:{ip}", 1, VENTANA_SEG):
        return
    hora = datetime.now(agenda.TZ).strftime("%d/%m/%Y %H:%M:%S")
    telegram.enviar_telegram(f"{titulo}\nHora (Perú): {hora}\nIP: {ip}\nIntentos: {intentos}")


def bloqueo(ip: str, intentos: int) -> None:
    _avisar("bloqueo", "⚠️ Panel: intentos fallidos seguidos, acceso bloqueado temporalmente", ip, intentos)


def ip_nueva(ip: str, intentos: int) -> None:
    _avisar("ip_nueva", "🔐 Panel: inicio de sesión desde una IP nueva", ip, intentos)
