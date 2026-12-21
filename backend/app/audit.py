"""Registro de auditoría. Nunca guarda contraseñas, tokens ni valores sensibles."""

import logging

from fastapi import Request
from sqlalchemy.orm import Session

from .models import AuditLog
from .security import client_ip

log = logging.getLogger("nexvora.audit")


def audit(
    db: Session,
    request: Request | None,
    usuario: str,
    accion: str,
    entidad: str = "",
    entidad_id: object = "",
    detalle: str = "",
    commit: bool = True,
) -> None:
    ip = client_ip(request) if request is not None else ""
    db.add(
        AuditLog(
            usuario=usuario[:100],
            accion=accion[:40],
            entidad=entidad[:60],
            entidad_id=str(entidad_id)[:60],
            detalle=detalle[:2000],
            ip=ip,
        )
    )
    if commit:
        db.commit()
    log.info("audit accion=%s entidad=%s id=%s usuario=%s ip=%s", accion, entidad, entidad_id, usuario, ip)
