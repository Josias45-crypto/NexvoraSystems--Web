"""Esquemas Pydantic. Toda entrada usa `In` (extra="forbid": rechaza campos desconocidos)."""

import types
from datetime import datetime, time
from typing import Annotated, Literal, Optional, Union, get_args, get_origin

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, create_model
from pydantic.fields import FieldInfo

# --- Tipos reutilizables ---
Slug = Annotated[str, StringConstraints(min_length=1, max_length=150, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Celular = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\+?[0-9][0-9 ]{5,19}$")]
Soles = Annotated[int, Field(ge=0, le=10_000_000)]
Texto = Annotated[str, StringConstraints(max_length=2_000)]
TextoLargo = Annotated[str, StringConstraints(max_length=20_000)]
Markdown = Annotated[str, StringConstraints(max_length=100_000)]


class In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def _admite_none(annotation) -> bool:
    return get_origin(annotation) in (Union, types.UnionType) and type(None) in get_args(annotation)


def make_update(model: type[BaseModel]) -> type[BaseModel]:
    """Versión para PATCH: todos los campos opcionales, conservando sus validaciones.

    `__no_nulos__` lista los campos que no aceptan null explícito.
    """
    fields = {}
    no_nulos = set()
    for name, f in model.model_fields.items():
        info = FieldInfo.merge_field_infos(f, default=None)
        fields[name] = (Optional[f.annotation], info)
        if not _admite_none(f.annotation):
            no_nulos.add(name)
    upd = create_model(f"{model.__name__}Update", __config__=ConfigDict(extra="forbid"), **fields)
    upd.__no_nulos__ = no_nulos
    return upd


# --- Setting ---
ClaveSetting = Annotated[str, StringConstraints(min_length=1, max_length=100, pattern=r"^[a-z0-9_]+$")]


class SettingIn(In):
    clave: ClaveSetting
    valor: TextoLargo = ""


class SettingOut(ORM):
    id: int
    clave: str
    valor: str


class SettingsBulkIn(In):
    valores: dict[ClaveSetting, TextoLargo] = Field(max_length=200)


# --- Service ---
class ServiceIn(In):
    nombre: Annotated[str, StringConstraints(min_length=1, max_length=150)]
    slug: Slug
    descripcion: Texto = ""
    incluye_basico: Texto = ""
    precio_unico: Soles | None = None
    precio_mensual: Soles | None = None
    nota_precio: Annotated[str, StringConstraints(max_length=500)] = ""
    plazo: Annotated[str, StringConstraints(max_length=100)] = ""
    activo: bool = True
    orden: int = Field(default=0, ge=0, le=10_000)


class ServiceOut(ORM):
    id: int
    nombre: str
    slug: str
    descripcion: str
    incluye_basico: str
    precio_unico: int | None
    precio_mensual: int | None
    nota_precio: str
    plazo: str
    activo: bool
    orden: int


# --- Product (catálogo) ---
class ProductIn(In):
    nombre: Annotated[str, StringConstraints(min_length=1, max_length=150)]
    slug: Slug
    problema: Annotated[str, StringConstraints(max_length=400)] = ""
    beneficios: Annotated[str, StringConstraints(max_length=600)] = ""
    incluye: Annotated[str, StringConstraints(max_length=1_500)] = ""
    no_incluye: Annotated[str, StringConstraints(max_length=1_500)] = ""
    nota: Annotated[str, StringConstraints(max_length=500)] = ""
    precio_desde: Soles
    mantenimiento_mensual: Soles | None = None
    activo: bool = True
    orden: int = Field(default=0, ge=0, le=10_000)


class ProductOut(ORM):
    id: int
    nombre: str
    slug: str
    problema: str
    beneficios: str
    incluye: str
    no_incluye: str
    nota: str
    precio_desde: int
    mantenimiento_mensual: int | None
    activo: bool
    orden: int


# --- Extra ---
class ExtraIn(In):
    nombre: Annotated[str, StringConstraints(min_length=1, max_length=150)]
    precio: Soles
    service_ids: list[Annotated[int, Field(ge=1)]] = Field(default=[], max_length=100)  # vacío = todos


class ExtraOut(ORM):
    id: int
    nombre: str
    precio: int
    service_ids: list[int]


# --- ComplexityLevel ---
class ComplexityIn(In):
    nombre: Annotated[str, StringConstraints(min_length=1, max_length=50)]
    multiplicador: float = Field(gt=0, le=10)
    descripcion: Texto = ""


class ComplexityOut(ORM):
    id: int
    nombre: str
    multiplicador: float
    descripcion: str


# --- KnowledgeEntry ---
class KnowledgeIn(In):
    categoria: Annotated[str, StringConstraints(min_length=1, max_length=80, pattern=r"^[a-z0-9_]+$")]
    titulo: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    contenido: Annotated[str, StringConstraints(min_length=1, max_length=10_000)]
    activo: bool = True
    orden: int = Field(default=0, ge=0, le=10_000)


class KnowledgeOut(ORM):
    id: int
    categoria: str
    titulo: str
    contenido: str
    activo: bool
    orden: int


# --- Availability ---
class AvailabilityIn(In):
    dia_semana: int = Field(ge=0, le=6, description="0=lunes ... 6=domingo")
    hora_inicio: time
    hora_fin: time
    minutos_por_cita: int = Field(default=30, ge=5, le=480)


class AvailabilityOut(ORM):
    id: int
    dia_semana: int
    hora_inicio: time
    hora_fin: time
    minutos_por_cita: int


# --- Appointment ---
EstadoCita = Literal["pendiente_agendar", "pendiente", "confirmada", "cancelada", "completada"]


class AppointmentIn(In):
    nombre: Annotated[str, StringConstraints(min_length=1, max_length=150)]
    celular: Celular
    correo: EmailStr | None = None
    negocio: Annotated[str, StringConstraints(max_length=200)] = ""
    necesidad: Texto = ""
    servicio_id: Annotated[int, Field(ge=1)] | None = None
    rango_estimado: Annotated[str, StringConstraints(max_length=100)] = ""
    fecha_hora: datetime | None = None
    estado: EstadoCita = "pendiente"
    resumen_chat: TextoLargo = ""


class AppointmentOut(ORM):
    id: int
    nombre: str
    celular: str
    correo: str | None
    negocio: str
    necesidad: str
    servicio_id: int | None
    rango_estimado: str
    fecha_hora: datetime | None = None
    estado: str
    resumen_chat: str
    creado: datetime | None = None


# --- Media ---
UsoMedia = Annotated[str, StringConstraints(max_length=100, pattern=r"^[a-z0-9_-]*$")]


class MediaIn(In):
    uso: UsoMedia = ""


class MediaOut(ORM):
    id: int
    archivo: str
    tipo: str
    uso: str
    url: str
    creado: datetime | None = None


# --- Auth ---
class LoginIn(In):
    usuario: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    password: Annotated[str, StringConstraints(min_length=1, max_length=128)]


# --- Cotización ---
class QuoteIn(In):
    servicio: Slug = Field(description="slug del servicio")
    extras: list[Annotated[int, Field(ge=1)]] = Field(default=[], max_length=50, description="ids de extras")
    complejidad: Annotated[int, Field(ge=1)] | Annotated[str, StringConstraints(min_length=1, max_length=50)] = Field(
        description="id o nombre del nivel de complejidad"
    )


class QuoteOut(BaseModel):
    servicio: str
    complejidad: str
    multiplicador: float
    base: int
    extras_total: int
    porcentaje: float
    estimado: int
    minimo: int
    maximo: int
    precio_mensual: int | None
    nota_precio: str
    lanzamiento: dict | None = None
    aviso: str


# --- Post (novedades) ---
class PostIn(In):
    titulo: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    slug: Annotated[str, StringConstraints(min_length=1, max_length=200, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
    resumen: Annotated[str, StringConstraints(max_length=600)] = ""
    contenido: Markdown = ""
    imagen_id: Annotated[int, Field(ge=1)] | None = None
    etiqueta: Annotated[str, StringConstraints(max_length=60)] = ""
    publicado: bool = False
    fecha: datetime | None = None  # vacío = ahora


class PostOut(ORM):
    id: int
    titulo: str
    slug: str
    resumen: str
    contenido: str
    imagen_id: int | None
    etiqueta: str
    publicado: bool
    fecha: datetime | None = None
    imagen_url: str | None = None


class PostSummary(ORM):
    titulo: str
    slug: str
    resumen: str
    etiqueta: str
    fecha: datetime | None = None
    imagen_url: str | None = None


class PostPublic(PostSummary):
    contenido: str


class PostPage(BaseModel):
    items: list[PostSummary]
    total: int
    page: int
    size: int
    pages: int


# --- Servicio público (detalle) ---
class ExtraPublic(ORM):
    id: int
    nombre: str
    precio: int


class ServicePublic(ServiceOut):
    extras: list[ExtraPublic] = []
    imagenes: list[str] = []


# --- Auditoría ---
class AuditOut(ORM):
    id: int
    fecha: datetime
    usuario: str
    accion: str
    entidad: str
    entidad_id: str
    detalle: str
    ip: str


# --- Chat IA ---
class ChatTurno(In):
    role: Literal["user", "assistant"]
    content: Annotated[str, StringConstraints(min_length=1, max_length=2_000)]


class ChatIn(In):
    session_id: Annotated[str, StringConstraints(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")]
    mensaje: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]
    historial: list[ChatTurno] = Field(default=[], max_length=60)


class ChatOut(BaseModel):
    respuesta: str
    lead_guardado: bool = False
    limite: bool = False


class ChatWelcomeOut(BaseModel):
    mensaje: str
    limite: bool = False
