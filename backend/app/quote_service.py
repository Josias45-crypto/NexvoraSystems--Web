"""Cotización contra la BD. La fórmula vive solo en `quote.py`; aquí se resuelven servicio, extras y nivel."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models as m
from . import schemas as s
from .quote import calcular_rango


class QuoteError(Exception):
    def __init__(self, status: int, mensaje: str):
        super().__init__(mensaje)
        self.status = status


def setting_map(db: Session) -> dict[str, str]:
    return {x.clave: x.valor for x in db.scalars(select(m.Setting))}


def as_bool(v: str | None) -> bool:
    return (v or "").strip().lower() in ("1", "true", "si", "sí", "yes")


def as_float(v: str | None, default: float) -> float:
    try:
        return float(v) if v not in (None, "") else default
    except ValueError:
        return default


def estimar(db: Session, servicio_slug: str, extras_ids: list[int], complejidad: int | str) -> s.QuoteOut:
    servicio = db.scalars(
        select(m.Service).where(m.Service.slug == servicio_slug, m.Service.activo.is_(True))
    ).first()
    if servicio is None:
        raise QuoteError(404, "Servicio no encontrado")
    if servicio.precio_unico is None:
        raise QuoteError(422, "Este servicio no tiene precio base para cotizar")

    if isinstance(complejidad, int) or str(complejidad).isdigit():
        nivel = db.get(m.ComplexityLevel, int(complejidad))
    else:
        nivel = db.scalars(
            select(m.ComplexityLevel).where(func.lower(m.ComplexityLevel.nombre) == str(complejidad).lower())
        ).first()
    if nivel is None:
        raise QuoteError(404, "Nivel de complejidad no encontrado")

    ids = list(dict.fromkeys(extras_ids))
    extras = db.scalars(select(m.Extra).where(m.Extra.id.in_(ids))).all() if ids else []
    if len(extras) != len(ids):
        raise QuoteError(404, "Algún extra no existe")
    for e in extras:
        if e.servicios and servicio not in e.servicios:
            raise QuoteError(422, f"El extra '{e.nombre}' no aplica a {servicio.nombre}")

    cfg = setting_map(db)
    porcentaje = as_float(cfg.get("rango_porcentaje"), 15)
    rango = calcular_rango(servicio.precio_unico, [e.precio for e in extras], nivel.multiplicador, porcentaje)

    lanzamiento = None
    if as_bool(cfg.get("precio_lanzamiento_activo")):
        desc = as_float(cfg.get("precio_lanzamiento_descuento"), 0)
        f = 1 - desc / 100
        r2 = calcular_rango(servicio.precio_unico * f, [e.precio * f for e in extras], nivel.multiplicador, porcentaje)
        lanzamiento = {"descuento": desc, "estimado": r2.estimado, "minimo": r2.minimo, "maximo": r2.maximo}

    return s.QuoteOut(
        servicio=servicio.nombre,
        complejidad=nivel.nombre,
        multiplicador=nivel.multiplicador,
        base=servicio.precio_unico,
        extras_total=sum(e.precio for e in extras),
        porcentaje=porcentaje,
        estimado=rango.estimado,
        minimo=rango.minimo,
        maximo=rango.maximo,
        precio_mensual=servicio.precio_mensual,
        nota_precio=servicio.nota_precio,
        lanzamiento=lanzamiento,
        aviso="Rango aproximado. El precio final se define en la reunión de diagnóstico gratuita.",
    )
