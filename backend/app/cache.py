"""Redis opcional (fase 4.5). Sin REDIS_URL (o sin el paquete `redis`) todo sigue en memoria."""

import logging
import threading
import time

from .config import get_settings

try:  # dependencia opcional
    import redis as _redis
except ImportError:  # pragma: no cover
    _redis = None

log = logging.getLogger("nexvora.cache")
_client = None
_url = None
_lock = threading.Lock()
_caida_hasta = 0.0


def get_redis():
    """Cliente Redis o None (sin configurar, sin paquete o caído hace poco)."""
    global _client, _url, _caida_hasta
    url = get_settings().REDIS_URL.strip()
    if not url or _redis is None or time.monotonic() < _caida_hasta:
        return None
    with _lock:
        if _client is None or _url != url:
            _client = _redis.Redis.from_url(url, socket_timeout=1, socket_connect_timeout=1, decode_responses=True)
            _url = url
    return _client


def marcar_caido(e: Exception) -> None:
    """Un fallo de Redis no tumba el sitio: se vuelve a memoria 30 s y se reintenta."""
    global _caida_hasta
    _caida_hasta = time.monotonic() + 30
    log.error("Redis no disponible, uso memoria: %s", type(e).__name__)


def cache_get(clave: str) -> str | None:
    r = get_redis()
    if r is None:
        return None
    try:
        return r.get(f"nexvora:{clave}")
    except Exception as e:  # noqa: BLE001
        marcar_caido(e)
        return None


def cache_set(clave: str, valor: str, segundos: int) -> None:
    r = get_redis()
    if r is None:
        return
    try:
        r.set(f"nexvora:{clave}", valor, ex=segundos)
    except Exception as e:  # noqa: BLE001
        marcar_caido(e)
