"""Fórmula de cotización.

precio = (base_servicio + suma_extras) × multiplicador_complejidad
rango  = precio ± porcentaje
Todos los montos se redondean a la decena más cercana (mitades hacia arriba).
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Iterable


@dataclass(frozen=True)
class Rango:
    estimado: int
    minimo: int
    maximo: int


def redondear_decena(valor: Decimal | float | int) -> int:
    d = Decimal(str(valor)) / 10
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)) * 10


def calcular_rango(
    base: int | float,
    extras: Iterable[int | float] = (),
    multiplicador: float = 1.0,
    porcentaje: float = 15,
) -> Rango:
    if base < 0 or multiplicador <= 0 or porcentaje < 0 or porcentaje >= 100:
        raise ValueError("Parámetros de cotización inválidos")
    extras = list(extras)
    if any(e < 0 for e in extras):
        raise ValueError("Los extras no pueden ser negativos")

    precio = (Decimal(str(base)) + sum((Decimal(str(e)) for e in extras), Decimal(0))) * Decimal(
        str(multiplicador)
    )
    p = Decimal(str(porcentaje)) / 100
    return Rango(
        estimado=redondear_decena(precio),
        minimo=redondear_decena(precio * (1 - p)),
        maximo=redondear_decena(precio * (1 + p)),
    )
