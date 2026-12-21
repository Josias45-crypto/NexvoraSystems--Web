"""Recordatorio diario de citas por Telegram (APScheduler dentro del mismo backend)."""

import logging
from datetime import datetime, time, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models as m
from . import telegram
from .agenda import TZ, ahora_lima, texto_dia
from .config import get_settings
from .database import SessionLocal

log = logging.getLogger("nexvora.scheduler")
_scheduler: BackgroundScheduler | None = None


def recordatorio_diario(db: Session | None = None, ahora: datetime | None = None) -> bool:
    """Manda a Telegram las citas confirmadas de hoy. Sin citas no manda nada. Devuelve si envió."""
    propia = db is None
    db = db or SessionLocal()
    try:
        hoy = (ahora or ahora_lima()).date()
        citas = db.scalars(
            select(m.Appointment)
            .where(
                m.Appointment.estado == "confirmada",
                m.Appointment.fecha_hora >= datetime.combine(hoy, time.min),
                m.Appointment.fecha_hora < datetime.combine(hoy + timedelta(days=1), time.min),
            )
            .order_by(m.Appointment.fecha_hora)
        ).all()
        if not citas:
            return False
        n = len(citas)
        lineas = [f"Hoy tienes {n} {'cita' if n == 1 else 'citas'} ({texto_dia(hoy)}):"]
        for c in citas:
            neg = f" · {c.negocio}" if c.negocio else ""
            lineas.append(f"• {c.fecha_hora:%H:%M} – {c.nombre}{neg} · {c.celular}")
        return telegram.enviar_telegram("\n".join(lineas))
    except Exception:  # noqa: BLE001  (el job nunca debe morir por un error puntual)
        log.exception("Falló el recordatorio diario")
        return False
    finally:
        if propia:
            db.close()


def iniciar() -> None:
    global _scheduler
    cfg = get_settings()
    if not cfg.SCHEDULER_ENABLED or _scheduler is not None:
        return
    _scheduler = BackgroundScheduler(timezone=TZ)
    _scheduler.add_job(
        recordatorio_diario,
        CronTrigger(hour=cfg.RECORDATORIO_HORA, minute=0, timezone=TZ),
        id="recordatorio_diario",
        coalesce=True,
        misfire_grace_time=3600,
        replace_existing=True,
    )
    _scheduler.start()
    log.info("Recordatorio diario programado a las %02d:00 (hora de Perú)", cfg.RECORDATORIO_HORA)


def detener() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
