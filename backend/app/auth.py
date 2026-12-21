from datetime import datetime, timedelta, timezone
from functools import lru_cache

import bcrypt
import jwt
from fastapi import Cookie, HTTPException, status

from .config import get_settings

COOKIE_NAME = "nexvora_admin"
ALGORITHM = "HS256"


@lru_cache
def _admin_hash() -> bytes:
    pwd = get_settings().ADMIN_PASSWORD
    if not pwd:
        raise RuntimeError("ADMIN_PASSWORD no está definido en .env")
    if pwd.startswith(("$2a$", "$2b$", "$2y$")):
        return pwd.encode()
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt())


def _secret() -> str:
    secret = get_settings().JWT_SECRET
    if not secret or len(secret) < 32:
        raise RuntimeError("JWT_SECRET debe definirse en .env (mínimo 32 caracteres)")
    return secret


def verify_credentials(usuario: str, password: str) -> bool:
    ok_user = usuario == get_settings().ADMIN_USER
    ok_pwd = bcrypt.checkpw(password.encode(), _admin_hash())
    return ok_user and ok_pwd


def create_token(usuario: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=get_settings().JWT_EXPIRE_HOURS)
    return jwt.encode({"sub": usuario, "exp": exp}, _secret(), algorithm=ALGORITHM)


def require_admin(token: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> str:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No autenticado")
    try:
        payload = jwt.decode(token, _secret(), algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión inválida o expirada")
    if payload.get("sub") != get_settings().ADMIN_USER:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión inválida")
    return payload["sub"]
