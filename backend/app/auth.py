import hmac
import logging
from datetime import datetime, timedelta, timezone
from functools import lru_cache

import bcrypt
import jwt
from fastapi import Cookie, Header, HTTPException, Request, status

from .config import get_settings
from .security import CSRF_COOKIE, UNSAFE_METHODS, new_csrf_token, tokens_equal

COOKIE_NAME = "nexvora_admin"
ALGORITHM = "HS256"
log = logging.getLogger("nexvora.auth")

# Textos de ejemplo que no sirven como secreto en producción.
_SECRETOS_DE_EJEMPLO = ("cambia", "change", "default", "secret", "ejemplo", "example", "minimo", "mínimo")


@lru_cache
def _admin_hash() -> bytes:
    pwd = get_settings().ADMIN_PASSWORD
    if not pwd:
        raise RuntimeError("ADMIN_PASSWORD no está definido en .env")
    if pwd.startswith(("$2a$", "$2b$", "$2y$")):
        return pwd.encode()
    if get_settings().is_production:
        raise RuntimeError("En producción ADMIN_PASSWORD debe ser un hash bcrypt")
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt())


def _secret() -> str:
    cfg = get_settings()
    secret = cfg.JWT_SECRET.strip()
    motivo = ""
    if len(secret) < 32:
        motivo = "está vacío o tiene menos de 32 caracteres"
    elif cfg.is_production and (len(set(secret)) < 10 or any(x in secret.lower() for x in _SECRETOS_DE_EJEMPLO)):
        motivo = "es un valor de ejemplo o por defecto"
    if motivo:
        msg = (
            f"JWT_SECRET {motivo}. Genera uno con: "
            'python -c "import secrets;print(secrets.token_urlsafe(48))" y ponlo en .env'
        )
        log.critical("La aplicación no puede iniciar: %s", msg)
        raise RuntimeError(msg)
    return secret


def check_config() -> None:
    """Falla al arrancar si faltan secretos (no esperar al primer login)."""
    _secret()
    _admin_hash()


def verify_credentials(usuario: str, password: str) -> bool:
    ok_user = hmac.compare_digest(usuario.encode(), get_settings().ADMIN_USER.encode())
    # bcrypt se ejecuta siempre contra el mismo hash: igual tiempo (mismo coste) exista o no el usuario.
    ok_pwd = bcrypt.checkpw(password.encode()[:72], _admin_hash())
    return ok_user and ok_pwd


def create_session(usuario: str) -> tuple[str, str]:
    """Devuelve (jwt, csrf). El token CSRF va firmado dentro del JWT y también en una cookie legible."""
    csrf = new_csrf_token()
    exp = datetime.now(timezone.utc) + timedelta(hours=get_settings().sesion_horas)
    token = jwt.encode({"sub": usuario, "exp": exp, "csrf": csrf}, _secret(), algorithm=ALGORITHM)
    return token, csrf


def _decode(token: str | None) -> dict:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No autenticado")
    try:
        payload = jwt.decode(
            token, _secret(), algorithms=[ALGORITHM], options={"require": ["exp", "sub", "csrf"]}
        )
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión inválida o expirada")
    if not hmac.compare_digest(str(payload.get("sub")), get_settings().ADMIN_USER):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión inválida")
    return payload


def require_admin(
    request: Request,
    token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    csrf_cookie: str | None = Cookie(default=None, alias=CSRF_COOKIE),
    csrf_header: str | None = Header(default=None, alias="X-CSRF-Token"),
) -> str:
    """Sesión válida obligatoria; en métodos que escriben, además token CSRF (double submit firmado)."""
    payload = _decode(token)
    if request.method in UNSAFE_METHODS:
        if not (tokens_equal(csrf_header, csrf_cookie) and tokens_equal(csrf_header, payload["csrf"])):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Token CSRF inválido o ausente")
    return payload["sub"]
