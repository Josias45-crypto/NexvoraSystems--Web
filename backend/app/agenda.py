"""Agenda: horarios libres según Availability y citas "confirmada", textos de fecha y avisos.

Las fechas de las citas se guardan como hora local de Perú (naive, UTC-5 sin horario de verano).
"""

from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models as m

try:
    from zoneinfo import ZoneInfo

    TZ = ZoneInfo("America/Lima")
except Exception:  # sin base tzdata: Lima es UTC-5 todo el año
    TZ = timezone(timedelta(hours=-5))

HORIZONTE_DIAS = 30  # hasta dónde se aceptan reservas
ANTICIPACION_MIN = 60  # no se ofrece lo que empieza en menos de 1 hora
MAX_OPCIONES = 8
MAX_POR_DIA = 3

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]


def ahora_lima() -> datetime:
    return datetime.now(TZ).replace(tzinfo=None)


def a_lima_naive(dt: datetime) -> datetime:
    """Una fecha con zona se pasa a hora de Perú; una sin zona ya se toma como hora de Perú."""
    return dt.astimezone(TZ).replace(tzinfo=None) if dt.tzinfo else dt


def texto_dia(d: date) -> str:
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


def texto_hora(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def texto_fecha_hora(dt: datetime) -> str:
    return f"{texto_dia(dt.date())}, {texto_hora(dt)}"


def _grilla(db: Session, desde: datetime, hasta_dia: date) -> list[tuple[datetime, int]]:
    """Todos los inicios posibles (según Availability) desde `desde` hasta `hasta_dia`, con su duración."""
    por_dia: dict[int, list[m.Availability]] = {}
    for a in db.scalars(select(m.Availability).order_by(m.Availability.hora_inicio)):
        por_dia.setdefault(a.dia_semana, []).append(a)
    out: list[tuple[datetime, int]] = []
    d = desde.date()
    while d <= hasta_dia:
        for a in por_dia.get(d.weekday(), []):
            paso = max(5, a.minutos_por_cita)
            ini = datetime.combine(d, a.hora_inicio)
            fin = datetime.combine(d, a.hora_fin)
            while ini + timedelta(minutes=paso) <= fin:
                if ini >= desde:
                    out.append((ini, paso))
                ini += timedelta(minutes=paso)
        d += timedelta(days=1)
    return sorted(set(out))


def _ocupados(db: Session, desde: datetime, excluir_id: int | None = None) -> list[datetime]:
    q = select(m.Appointment.fecha_hora).where(
        m.Appointment.estado == "confirmada", m.Appointment.fecha_hora.is_not(None), m.Appointment.fecha_hora >= desde - timedelta(days=1)
    )
    if excluir_id is not None:
        q = q.where(m.Appointment.id != excluir_id)
    return list(db.scalars(q))


def _choca(inicio: datetime, minutos: int, ocupados: list[datetime]) -> bool:
    fin = inicio + timedelta(minutes=minutos)
    return any(inicio <= o < fin or o <= inicio < o + timedelta(minutes=minutos) for o in ocupados)


def hay_choque(db: Session, fecha: datetime, excluir_id: int | None = None) -> bool:
    """¿Ya hay una cita confirmada que se pisa con `fecha`? (para reprogramar desde el panel)"""
    dia = fecha.weekday()
    minutos = next((a.minutos_por_cita for a in db.scalars(select(m.Availability).where(m.Availability.dia_semana == dia))), 30)
    return _choca(fecha, minutos, _ocupados(db, fecha, excluir_id))


def slots_libres(db: Session, dias: int = HORIZONTE_DIAS, ahora: datetime | None = None) -> list[datetime]:
    """Horarios libres (orden cronológico) en los próximos `dias` días hábiles. Sin tope de cantidad."""
    ahora = ahora or ahora_lima()
    desde = ahora + timedelta(minutes=ANTICIPACION_MIN)
    grilla = _grilla(db, desde, ahora.date() + timedelta(days=HORIZONTE_DIAS))
    ocupados = _ocupados(db, desde)
    libres = [ini for ini, paso in grilla if not _choca(ini, paso, ocupados)]
    # "Días hábiles": solo cuentan los días que tienen algún horario libre.
    dias_ok: list[date] = []
    for s in libres:
        if s.date() not in dias_ok:
            dias_ok.append(s.date())
    permitidos = set(dias_ok[: max(1, dias)])
    return [s for s in libres if s.date() in permitidos]


def horarios_libres(db: Session, dias: int = 5, ahora: datetime | None = None, maximo: int | None = None) -> list[dict]:
    """Horarios libres agrupados por día: [{"fecha": date, "horas": [datetime, ...]}].

    Con `maximo`, se limita el total priorizando los más próximos y repartiendo (hasta MAX_POR_DIA por día,
    espaciados dentro del día para dar opciones de mañana y tarde).
    """
    por_dia: dict[date, list[datetime]] = {}
    for s in slots_libres(db, dias, ahora):
        por_dia.setdefault(s.date(), []).append(s)
    grupos = []
    restante = maximo
    for d, horas in por_dia.items():
        if maximo is not None:
            if restante <= 0:
                break
            n = min(MAX_POR_DIA, restante, len(horas))
            paso = len(horas) / n
            horas = [horas[int(i * paso)] for i in range(n)]
            restante -= len(horas)
        grupos.append({"fecha": d, "horas": horas})
    return grupos
