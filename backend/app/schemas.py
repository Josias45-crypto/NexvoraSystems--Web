from datetime import datetime, time
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, create_model


def make_update(model: type[BaseModel]) -> type[BaseModel]:
    """Versión con todos los campos opcionales (para PATCH)."""
    fields = {
        name: (Optional[f.annotation], None) for name, f in model.model_fields.items()
    }
    return create_model(f"{model.__name__}Update", **fields)


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Setting ---
class SettingIn(BaseModel):
    clave: str = Field(min_length=1, max_length=100)
    valor: str = ""


class SettingOut(SettingIn, ORM):
    id: int


# --- Service ---
class ServiceIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    slug: str = Field(min_length=1, max_length=150, pattern=r"^[a-z0-9-]+$")
    descripcion: str = ""
    incluye_basico: str = ""
    precio_unico: int | None = Field(default=None, ge=0)
    precio_mensual: int | None = Field(default=None, ge=0)
    nota_precio: str = ""
    plazo: str = Field(default="", max_length=100)
    activo: bool = True
    orden: int = 0


class ServiceOut(ServiceIn, ORM):
    id: int


# --- Extra ---
class ExtraIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    precio: int = Field(ge=0)
    service_ids: list[int] = []  # vacío = aplica a todos


class ExtraOut(ExtraIn, ORM):
    id: int


# --- ComplexityLevel ---
class ComplexityIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=50)
    multiplicador: float = Field(gt=0)
    descripcion: str = ""


class ComplexityOut(ComplexityIn, ORM):
    id: int


# --- KnowledgeEntry ---
class KnowledgeIn(BaseModel):
    categoria: str = Field(min_length=1, max_length=80)
    titulo: str = Field(min_length=1, max_length=200)
    contenido: str
    activo: bool = True
    orden: int = 0


class KnowledgeOut(KnowledgeIn, ORM):
    id: int


# --- Availability ---
class AvailabilityIn(BaseModel):
    dia_semana: int = Field(ge=0, le=6, description="0=lunes ... 6=domingo")
    hora_inicio: time
    hora_fin: time
    minutos_por_cita: int = Field(default=30, gt=0)


class AvailabilityOut(AvailabilityIn, ORM):
    id: int


# --- Appointment ---
EstadoCita = Literal["pendiente", "confirmada", "cancelada", "completada"]


class AppointmentIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    celular: str = Field(min_length=6, max_length=30)
    correo: str | None = None
    negocio: str = ""
    necesidad: str = ""
    servicio_id: int | None = None
    rango_estimado: str = ""
    fecha_hora: datetime
    estado: EstadoCita = "pendiente"
    resumen_chat: str = ""


class AppointmentOut(AppointmentIn, ORM):
    id: int
    creado: datetime | None = None


# --- Media ---
class MediaIn(BaseModel):
    uso: str = ""


class MediaOut(ORM):
    id: int
    archivo: str
    tipo: str
    uso: str
    url: str
    creado: datetime | None = None


# --- Post (novedades) ---
class PostIn(BaseModel):
    titulo: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=200, pattern=r"^[a-z0-9-]+$")
    resumen: str = ""
    contenido: str = Field(default="", description="Markdown")
    imagen_id: int | None = None
    etiqueta: str = Field(default="", max_length=60)
    publicado: bool = False
    fecha: datetime | None = None  # vacío = ahora


class PostOut(PostIn, ORM):
    id: int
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


# --- Auth ---
class LoginIn(BaseModel):
    usuario: str
    password: str


# --- Cotización ---
class QuoteIn(BaseModel):
    servicio: str = Field(description="slug del servicio")
    extras: list[int] = Field(default=[], description="ids de extras")
    complejidad: int | str = Field(description="id o nombre del nivel de complejidad")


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
