"""Utilidades de seguridad: IP del cliente, rate limit, CSRF y cabeceras HTTP."""

import hashlib
import hmac
import ipaddress
import secrets
import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware

from . import cache
from .config import get_settings

CSRF_COOKIE = "nexvora_csrf"
CSRF_HEADER = "X-CSRF-Token"
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _ip_valida(valor: str | None) -> str | None:
    try:
        return str(ipaddress.ip_address((valor or "").strip()))
    except ValueError:
        return None


def client_ip(request: Request) -> str:
    """IP del visitante. Con TRUST_PROXY_HEADERS (detrás del túnel de Cloudflare) se lee de las cabeceras,
    pero solo si la conexión directa viene de una red privada/loopback (el proxy); desde una IP pública
    se ignoran, así nadie puede falsear su IP.

    Orden: CF-Connecting-IP (Cloudflare la sobrescribe siempre) → X-Forwarded-For, tomando la entrada más
    a la derecha (la que añadió Cloudflare; las de la izquierda las puede escribir el cliente)."""
    directa = request.client.host if request.client else ""
    if get_settings().TRUST_PROXY_HEADERS:
        peer = _ip_valida(directa)
        if peer and not ipaddress.ip_address(peer).is_global:
            ip = _ip_valida(request.headers.get("cf-connecting-ip"))
            if not ip:
                for parte in reversed(request.headers.get("x-forwarded-for", "").split(",")):
                    ip = _ip_valida(parte)
                    if ip:
                        break
            if ip:
                return ip
    return directa or "desconocida"


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def tokens_equal(a: str | None, b: str | None) -> bool:
    return bool(a) and bool(b) and hmac.compare_digest(str(a), str(b))


# --- Rate limit en memoria (un solo proceso; suficiente para el servidor casero) ---
class SlidingWindow:
    """Cuenta eventos por clave en una ventana deslizante."""

    def __init__(self) -> None:
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, window: float, now: float) -> deque[float]:
        q = self._events[key]
        while q and q[0] <= now - window:
            q.popleft()
        return q

    def hit(self, key: str, limit: int, window: float) -> bool:
        """Registra un evento; devuelve False si se superó el límite."""
        now = time.monotonic()
        with self._lock:
            q = self._prune(key, window, now)
            if len(q) >= limit:
                return False
            q.append(now)
            return True

    def count(self, key: str, window: float) -> int:
        with self._lock:
            return len(self._prune(key, window, time.monotonic()))

    def add(self, key: str) -> None:
        with self._lock:
            self._events[key].append(time.monotonic())

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._events.clear()
            else:
                self._events.pop(key, None)


class RedisWindow(SlidingWindow):
    """Misma interfaz que SlidingWindow; usa Redis si hay REDIS_URL y cae a memoria si no responde."""

    def _zkey(self, key: str) -> str:
        return f"nexvora:rl:{key}"

    def hit(self, key: str, limit: int, window: float) -> bool:
        r = cache.get_redis()
        if r is None:
            return super().hit(key, limit, window)
        try:
            now = time.time()
            k = self._zkey(key)
            pipe = r.pipeline()
            pipe.zremrangebyscore(k, 0, now - window)
            pipe.zcard(k)
            _, n = pipe.execute()
            if n >= limit:
                return False
            r.zadd(k, {f"{now}:{secrets.token_hex(4)}": now})
            r.expire(k, int(window) + 1)
            return True
        except Exception as e:  # noqa: BLE001
            cache.marcar_caido(e)
            return super().hit(key, limit, window)

    def reset(self, key: str | None = None) -> None:
        super().reset(key)
        r = cache.get_redis()
        if r is None:
            return
        try:
            if key is not None:
                r.delete(self._zkey(key))
            else:
                for k in r.scan_iter("nexvora:rl:*"):
                    r.delete(k)
        except Exception as e:  # noqa: BLE001
            cache.marcar_caido(e)


class LoginGuard:
    """Fuerza bruta en el login: cuenta por IP y por usuario; tras N intentos seguidos sin éxito, bloqueo temporal.

    Usa Redis si hay REDIS_URL y memoria si no (o si Redis falla). El intento se cuenta ANTES de comprobar la
    contraseña, así una ráfaga de peticiones simultáneas no se salta el límite. El contador se olvida tras
    LOGIN_VENTANA_MIN sin intentos o al entrar bien. Ningún bloqueo es permanente.
    """

    PREFIJO = "nexvora:login"

    def __init__(self) -> None:
        self._cuentas: dict[str, tuple[int, float]] = {}  # clave -> (intentos, caduca)
        self._bloqueos: dict[str, float] = {}  # clave -> fin del bloqueo
        self._lock = threading.Lock()

    @staticmethod
    def _claves(ip: str, usuario: str) -> tuple[str, str]:
        # El usuario escrito se guarda solo como hash (alguien podría teclear ahí su contraseña).
        huella = hashlib.sha256(usuario.strip().lower().encode()).hexdigest()[:32]
        return f"ip:{ip}", f"u:{huella}"

    def reservar(self, ip: str, usuario: str) -> tuple[int, dict[str, int]]:
        """Devuelve (segundos de bloqueo, cuentas). Si no hay bloqueo, suma un intento a la IP y al usuario."""
        cfg = get_settings()
        claves = self._claves(ip, usuario)
        espera = max(self._espera(k) for k in claves)
        if espera:
            return espera, {}
        cuentas = {k: self._sumar(k, cfg.LOGIN_VENTANA_MIN * 60) for k in claves}
        excedidas = [k for k, n in cuentas.items() if n > cfg.LOGIN_MAX_INTENTOS]
        for k in excedidas:
            self._bloquear(k, cfg.LOGIN_BLOQUEO_MIN * 60)
        return (cfg.LOGIN_BLOQUEO_MIN * 60 if excedidas else 0), cuentas

    def fallo(self, cuentas: dict[str, int]) -> bool:
        """Confirma que el intento reservado falló. True si con él se activa un bloqueo."""
        cfg = get_settings()
        llenas = [k for k, n in cuentas.items() if n >= cfg.LOGIN_MAX_INTENTOS]
        for k in llenas:
            self._bloquear(k, cfg.LOGIN_BLOQUEO_MIN * 60)
        return bool(llenas)

    def exito(self, ip: str, usuario: str) -> None:
        for k in self._claves(ip, usuario):
            with self._lock:
                self._cuentas.pop(k, None)
            self._redis(lambda r, k=k: r.delete(f"{self.PREFIJO}:n:{k}"))

    def reset(self) -> None:
        with self._lock:
            self._cuentas.clear()
            self._bloqueos.clear()
        self._redis(lambda r: [r.delete(k) for k in r.scan_iter(f"{self.PREFIJO}:*")])

    # --- Almacenamiento ---
    @staticmethod
    def _redis(operacion):
        """Ejecuta `operacion` en Redis. None si no hay Redis o falló (se usa la memoria)."""
        r = cache.get_redis()
        if r is None:
            return None
        try:
            return operacion(r)
        except Exception as e:  # noqa: BLE001
            cache.marcar_caido(e)
            return None

    def _espera(self, clave: str) -> int:
        ttl = self._redis(lambda r: r.ttl(f"{self.PREFIJO}:b:{clave}"))
        with self._lock:
            restante = self._bloqueos.get(clave, 0) - time.monotonic()
            if restante <= 0:
                self._bloqueos.pop(clave, None)
        return max(ttl or 0, int(restante) + 1 if restante > 0 else 0, 0)

    def _sumar(self, clave: str, ventana: int) -> int:
        def en_redis(r):
            k = f"{self.PREFIJO}:n:{clave}"
            pipe = r.pipeline()
            pipe.incr(k)
            pipe.expire(k, ventana)
            return pipe.execute()[0]

        n = self._redis(en_redis)
        if n is not None:
            return n
        ahora = time.monotonic()
        with self._lock:
            if len(self._cuentas) > 1000:  # no acumular claves viejas
                self._cuentas = {k: v for k, v in self._cuentas.items() if v[1] > ahora}
            n, caduca = self._cuentas.get(clave, (0, 0.0))
            n = n + 1 if caduca > ahora else 1
            self._cuentas[clave] = (n, ahora + ventana)
            return n

    def _bloquear(self, clave: str, segundos: int) -> None:
        def en_redis(r):
            r.set(f"{self.PREFIJO}:b:{clave}", "1", ex=segundos)
            r.delete(f"{self.PREFIJO}:n:{clave}")
            return True

        if self._redis(en_redis):
            return
        with self._lock:
            self._bloqueos[clave] = time.monotonic() + segundos
            self._cuentas.pop(clave, None)


login_guard = LoginGuard()
public_limiter = RedisWindow()


def rate_limit(nombre: str, limite: int, ventana_seg: int):
    """Dependencia FastAPI: limita peticiones por IP a `limite` cada `ventana_seg`."""

    def dep(request: Request) -> None:
        if not public_limiter.hit(f"{nombre}:{client_ip(request)}", limite, ventana_seg):
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                "Demasiadas solicitudes. Intenta de nuevo en un momento.",
                headers={"Retry-After": str(ventana_seg)},
            )

    return dep


# --- Cabeceras de seguridad ---
# CSP para la API y /uploads (no sirven HTML). FRONTEND_CSP es la del sitio y /admin: replica la de
# frontend/vite.config.js (mantener ambas iguales; la cubre un test).
FRONTEND_CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data:",
        "font-src 'self'",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)
API_CSP = "default-src 'none'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
UPLOADS_CSP = "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; sandbox; frame-ancestors 'none'"
PERMISSIONS_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        path = request.url.path
        h = response.headers
        h.setdefault("X-Content-Type-Options", "nosniff")
        h.setdefault("X-Frame-Options", "DENY")
        h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        h.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        h.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        h.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        if path.startswith("/uploads/"):
            h["Content-Security-Policy"] = UPLOADS_CSP
        elif path.startswith("/api/"):
            h["Content-Security-Policy"] = API_CSP
        elif not path.startswith(("/docs", "/redoc")):  # Swagger (solo desarrollo) usa CDN
            h["Content-Security-Policy"] = FRONTEND_CSP  # sitio estático, /admin y 404 del servidor
        if path.startswith("/admin"):
            h["X-Robots-Tag"] = "noindex, nofollow"
        if path.startswith("/api/"):
            if path.startswith(("/api/admin", "/api/auth")):
                h["X-Robots-Tag"] = "noindex, nofollow"
        if path.startswith("/api/") or path == "/admin" or path.startswith("/admin/"):
            h["Cache-Control"] = "no-store"
        if get_settings().is_production:
            h.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response
