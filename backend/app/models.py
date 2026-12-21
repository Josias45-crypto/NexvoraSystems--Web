from datetime import datetime, time

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
    Time,
    UniqueConstraint,
    column,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

# Precios en soles (S/), enteros.

extra_service = Table(
    "extra_service",
    Base.metadata,
    Column("extra_id", ForeignKey("extras.id", ondelete="CASCADE"), primary_key=True),
    Column("service_id", ForeignKey("services.id", ondelete="CASCADE"), primary_key=True),
)


class Setting(Base):
    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    clave: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    valor: Mapped[str] = mapped_column(Text, default="")


class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150))
    slug: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    descripcion: Mapped[str] = mapped_column(Text, default="")
    incluye_basico: Mapped[str] = mapped_column(Text, default="")
    precio_unico: Mapped[int | None] = mapped_column(Integer, nullable=True)
    precio_mensual: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nota_precio: Mapped[str] = mapped_column(Text, default="")
    plazo: Mapped[str] = mapped_column(String(100), default="")  # referencial, ej. "2–3 semanas"
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    orden: Mapped[int] = mapped_column(Integer, default=0)

    extras: Mapped[list["Extra"]] = relationship(
        secondary=extra_service, back_populates="servicios"
    )


class Product(Base):
    """Catálogo de productos (escalera de precios). Listas = un elemento por línea."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150))
    slug: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    problema: Mapped[str] = mapped_column(Text, default="")  # una frase, en lenguaje de cliente
    beneficios: Mapped[str] = mapped_column(Text, default="")  # 3 líneas
    incluye: Mapped[str] = mapped_column(Text, default="")
    no_incluye: Mapped[str] = mapped_column(Text, default="")
    nota: Mapped[str] = mapped_column(Text, default="")  # ej. versiones del producto
    precio_desde: Mapped[int] = mapped_column(Integer)
    mantenimiento_mensual: Mapped[int | None] = mapped_column(Integer, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    orden: Mapped[int] = mapped_column(Integer, default=0)


class Extra(Base):
    __tablename__ = "extras"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150), unique=True)
    precio: Mapped[int] = mapped_column(Integer)
    # Lista vacía = aplica a todos los servicios.
    servicios: Mapped[list[Service]] = relationship(
        secondary=extra_service, back_populates="extras"
    )

    @property
    def service_ids(self) -> list[int]:
        return [s.id for s in self.servicios]


class ComplexityLevel(Base):
    __tablename__ = "complexity_levels"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    multiplicador: Mapped[float] = mapped_column(Float, default=1.0)
    descripcion: Mapped[str] = mapped_column(Text, default="")


class KnowledgeEntry(Base):
    __tablename__ = "knowledge_entries"
    __table_args__ = (UniqueConstraint("categoria", "titulo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    categoria: Mapped[str] = mapped_column(String(80), index=True)
    titulo: Mapped[str] = mapped_column(String(200))
    contenido: Mapped[str] = mapped_column(Text)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    orden: Mapped[int] = mapped_column(Integer, default=0)


class Availability(Base):
    __tablename__ = "availability"

    id: Mapped[int] = mapped_column(primary_key=True)
    # 0 = lunes ... 6 = domingo
    dia_semana: Mapped[int] = mapped_column(Integer, index=True)
    hora_inicio: Mapped[time] = mapped_column(Time)
    hora_fin: Mapped[time] = mapped_column(Time)
    minutos_por_cita: Mapped[int] = mapped_column(Integer, default=30)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150))
    celular: Mapped[str] = mapped_column(String(30))
    correo: Mapped[str | None] = mapped_column(String(150), nullable=True)
    negocio: Mapped[str] = mapped_column(String(200), default="")
    necesidad: Mapped[str] = mapped_column(Text, default="")
    servicio_id: Mapped[int | None] = mapped_column(
        ForeignKey("services.id", ondelete="SET NULL"), nullable=True
    )
    rango_estimado: Mapped[str] = mapped_column(String(100), default="")
    # Nula mientras el estado sea "pendiente_agendar" (lead del chat sin horario).
    fecha_hora: Mapped[datetime | None] = mapped_column(DateTime, index=True, nullable=True)
    # pendiente_agendar | pendiente | confirmada | cancelada | completada
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    resumen_chat: Mapped[str] = mapped_column(Text, default="")
    # Sesión del chat que originó el lead (para que confirmar_cita solo toque el lead de esa conversación).
    session_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    creado: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    servicio: Mapped[Service | None] = relationship()

    # Un solo "confirmada" por horario: la BD decide quién gana si dos peticiones chocan.
    __table_args__ = (
        Index("uq_cita_confirmada_fecha", "fecha_hora", unique=True, sqlite_where=column("estado") == "confirmada"),
    )


class Media(Base):
    __tablename__ = "media"

    id: Mapped[int] = mapped_column(primary_key=True)
    archivo: Mapped[str] = mapped_column(String(255), unique=True)
    tipo: Mapped[str] = mapped_column(String(100))  # content-type, ej. image/png
    uso: Mapped[str] = mapped_column(String(100), default="", index=True)  # ej. foto_perfil
    creado: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    @property
    def url(self) -> str:
        return f"/uploads/{self.archivo}"


class Post(Base):
    """Novedades / blog."""

    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    resumen: Mapped[str] = mapped_column(Text, default="")
    contenido: Mapped[str] = mapped_column(Text, default="")  # markdown
    imagen_id: Mapped[int | None] = mapped_column(
        ForeignKey("media.id", ondelete="SET NULL"), nullable=True
    )
    etiqueta: Mapped[str] = mapped_column(String(60), default="")
    publicado: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)

    imagen: Mapped[Media | None] = relationship()

    @property
    def imagen_url(self) -> str | None:
        return self.imagen.url if self.imagen else None


class AuditLog(Base):
    """Registro de auditoría: logins y cambios en el admin (quién, qué, cuándo, IP)."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    usuario: Mapped[str] = mapped_column(String(100), default="")
    accion: Mapped[str] = mapped_column(String(40), index=True)  # login_ok, login_fallido, crear, editar, borrar, subir
    entidad: Mapped[str] = mapped_column(String(60), default="")
    entidad_id: Mapped[str] = mapped_column(String(60), default="")
    detalle: Mapped[str] = mapped_column(Text, default="")
    ip: Mapped[str] = mapped_column(String(64), default="")
