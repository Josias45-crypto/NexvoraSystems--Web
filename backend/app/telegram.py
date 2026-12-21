"""Avisos a Telegram (solo mensajes salientes, sin bot interactivo ni webhook).

Si falla o no está configurado, solo se registra en el log: nunca rompe el flujo del cliente.
El token va en la URL de la API, así que jamás se registra la URL ni la excepción completa.
"""

import logging

import httpx

from .config import get_settings

log = logging.getLogger("nexvora.telegram")
# httpx registra la URL de cada petición (INFO) y en Telegram la URL lleva el token: solo avisos/errores.
logging.getLogger("httpx").setLevel(logging.WARNING)
TIMEOUT_SEG = 6
MAX_CARACTERES = 3_500  # el límite de Telegram es 4096


def enviar_telegram(texto: str) -> bool:
    """Envía `texto` (plano, sin formato) al chat configurado. Devuelve True si Telegram lo aceptó."""
    cfg = get_settings()
    token, chat_id = cfg.TELEGRAM_BOT_TOKEN.strip(), cfg.TELEGRAM_CHAT_ID.strip()
    if not token or not chat_id:
        log.warning("Telegram sin configurar (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID): aviso omitido")
        return False
    try:
        r = httpx.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": texto[:MAX_CARACTERES], "disable_web_page_preview": True},
            timeout=TIMEOUT_SEG,
        )
    except httpx.HTTPError as e:
        log.error("Telegram: no se pudo enviar el aviso (%s)", type(e).__name__)
        return False
    except Exception as e:  # noqa: BLE001  (un aviso nunca debe tumbar la petición)
        log.error("Telegram: error inesperado (%s)", type(e).__name__)
        return False
    if r.status_code != 200:
        log.error("Telegram: respuesta HTTP %s: %s", r.status_code, r.text[:200])
        return False
    return True


if __name__ == "__main__":  # prueba manual: python -m app.telegram "texto"
    import sys

    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    ok = enviar_telegram(" ".join(sys.argv[1:]) or "Prueba de Nexvora Systems: Telegram funciona ✅")
    print("Enviado ✅" if ok else "No se pudo enviar (revisa el log)")
    raise SystemExit(0 if ok else 1)
