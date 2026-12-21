import io
import re
import uuid
import warnings

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import TypeAdapter, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from .. import agenda, sitebuild, telegram
from .. import schemas as s
from ..audit import audit
from ..auth import require_admin
from ..config import get_settings
from ..database import get_db
from .crud import crud_router

# Todo /api/admin/* exige sesión válida (y CSRF en métodos que escriben).
router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])


# --- Settings: validación por clave ---
SETTING_BOOL = {"mostrar_igv", "precio_lanzamiento_activo"}
SETTING_RANGO = {"rango_porcentaje": (0, 50), "precio_lanzamiento_descuento": (0, 90)}
_email = TypeAdapter(s.EmailStr)


def validar_setting(clave: str, valor: str) -> str:
    v = valor.strip()
    if clave in SETTING_BOOL:
        if v.lower() not in ("true", "false"):
            raise HTTPException(422, f"{clave}: debe ser true o false")
        return v.lower()
    if clave in SETTING_RANGO:
        lo, hi = SETTING_RANGO[clave]
        try:
            n = float(v)
        except ValueError:
            raise HTTPException(422, f"{clave}: debe ser un número")
        if not lo <= n <= hi:
            raise HTTPException(422, f"{clave}: debe estar entre {lo} y {hi}")
        return str(int(n)) if n == int(n) else str(n)
    if clave == "contacto_whatsapp" and v and not re.fullmatch(r"[0-9]{8,15}", v):
        raise HTTPException(422, "contacto_whatsapp: solo dígitos con código de país (ej. 51929201444)")
    if clave == "contacto_celular" and v and not re.fullmatch(r"\+?[0-9][0-9 ]{5,19}", v):
        raise HTTPException(422, "contacto_celular: formato de teléfono inválido")
    if clave == "contacto_correo" and v:
        try:
            _email.validate_python(v)
        except ValidationError:
            raise HTTPException(422, "contacto_correo: correo inválido")
    return valor


def _apply_setting(obj: m.Setting, data: dict, db: Session) -> None:
    clave = data.get("clave", obj.clave)
    if "valor" in data:
        data["valor"] = validar_setting(clave, data["valor"])
    for k, v in data.items():
        setattr(obj, k, v)


@router.put("/settings", response_model=list[s.SettingOut], tags=["admin:settings"])
def settings_bulk(
    body: s.SettingsBulkIn,
    request: Request,
    db: Session = Depends(get_db),
    usuario: str = Depends(require_admin),
):
    """Guarda varias claves a la vez (crea las que no existan)."""
    limpios = {k: validar_setting(k, v) for k, v in body.valores.items()}
    existentes = {
        x.clave: x for x in db.scalars(select(m.Setting).where(m.Setting.clave.in_(list(limpios))))
    }
    for clave, valor in limpios.items():
        if clave in existentes:
            existentes[clave].valor = valor
        else:
            db.add(m.Setting(clave=clave, valor=valor))
    db.commit()
    audit(db, request, usuario, "editar", "settings", "", "claves: " + ", ".join(sorted(limpios)))
    return db.scalars(select(m.Setting).order_by(m.Setting.clave)).all()


@router.get("/site/build", tags=["admin:sitio"])
def site_build_estado():
    """Estado de la última reconstrucción del sitio (build del frontend + pre-renderizado)."""
    return sitebuild.estado()


@router.post("/site/build", status_code=202, tags=["admin:sitio"])
def site_build_iniciar(request: Request, db: Session = Depends(get_db), usuario: str = Depends(require_admin)):
    """Dispara la reconstrucción en segundo plano. 409 si ya hay una en curso."""
    if not sitebuild.iniciar("panel"):
        raise HTTPException(409, "Ya hay una reconstrucción en curso.")
    audit(db, request, usuario, "reconstruir", "sitio")
    return sitebuild.estado()


def _apply_extra(obj: m.Extra, data: dict, db: Session) -> None:
    ids = data.pop("service_ids", None)
    for k, v in data.items():
        setattr(obj, k, v)
    if ids is not None:
        servicios = db.scalars(select(m.Service).where(m.Service.id.in_(ids))).all()
        if len(servicios) != len(set(ids)):
            raise HTTPException(422, "Algún service_id no existe")
        obj.servicios = list(servicios)


def _apply_availability(obj: m.Availability, data: dict, db: Session) -> None:
    for k, v in data.items():
        setattr(obj, k, v)
    if obj.hora_inicio and obj.hora_fin and obj.hora_inicio >= obj.hora_fin:
        raise HTTPException(422, "hora_inicio debe ser menor que hora_fin")


def _apply_post(obj: m.Post, data: dict, db: Session) -> None:
    if data.get("imagen_id") is not None and db.get(m.Media, data["imagen_id"]) is None:
        raise HTTPException(422, "imagen_id no existe")
    if "fecha" in data and data["fecha"] is None:
        data.pop("fecha")  # vacío = se mantiene (o ahora, al crear)
    for k, v in data.items():
        setattr(obj, k, v)


def _apply_appointment(obj: m.Appointment, data: dict, db: Session) -> None:
    if data.get("servicio_id") is not None and db.get(m.Service, data["servicio_id"]) is None:
        raise HTTPException(422, "servicio_id no existe")
    antes = obj.fecha_hora
    if data.get("fecha_hora") is not None:
        data["fecha_hora"] = agenda.a_lima_naive(data["fecha_hora"]).replace(second=0, microsecond=0)
    for k, v in data.items():
        setattr(obj, k, v)
    if obj.estado == "confirmada" and obj.fecha_hora is None:
        raise HTTPException(422, "Una cita confirmada necesita fecha y hora")
    if obj.estado == "confirmada" and agenda.hay_choque(db, obj.fecha_hora, obj.id):
        raise HTTPException(409, "Ya hay otra cita confirmada en ese horario. Elige otro.")
    # Se avisa por Telegram solo si se guardó bien (ver _appointment_saved).
    obj._aviso_fecha = (antes, obj.fecha_hora) if obj.fecha_hora is not None and obj.fecha_hora != antes else None


def _appointment_saved(obj: m.Appointment) -> None:
    cambio = getattr(obj, "_aviso_fecha", None)
    if not cambio:
        return
    antes, ahora = cambio
    obj._aviso_fecha = None
    if antes is None:
        titulo, fechas = "📅 Cita agendada desde el panel", f"Fecha y hora: {agenda.texto_fecha_hora(ahora)}"
    else:
        titulo = "🔄 Cita reprogramada"
        fechas = f"Antes: {agenda.texto_fecha_hora(antes)}\nAhora: {agenda.texto_fecha_hora(ahora)}"
    telegram.enviar_telegram(
        f"{titulo}\nNombre: {obj.nombre}\nCelular: {obj.celular}\nNegocio: {obj.negocio}\n{fechas}"
    )


router.include_router(
    crud_router("settings", m.Setting, s.SettingIn, s.SettingOut, (m.Setting.clave,), apply=_apply_setting)
)
router.include_router(crud_router("services", m.Service, s.ServiceIn, s.ServiceOut, (m.Service.orden,)))
router.include_router(crud_router("products", m.Product, s.ProductIn, s.ProductOut, (m.Product.orden,)))
router.include_router(
    crud_router("extras", m.Extra, s.ExtraIn, s.ExtraOut, (m.Extra.nombre,), apply=_apply_extra)
)
router.include_router(
    crud_router(
        "complexity-levels", m.ComplexityLevel, s.ComplexityIn, s.ComplexityOut, (m.ComplexityLevel.multiplicador,)
    )
)
router.include_router(
    crud_router(
        "knowledge", m.KnowledgeEntry, s.KnowledgeIn, s.KnowledgeOut, (m.KnowledgeEntry.categoria, m.KnowledgeEntry.orden)
    )
)
router.include_router(
    crud_router(
        "availability",
        m.Availability,
        s.AvailabilityIn,
        s.AvailabilityOut,
        (m.Availability.dia_semana, m.Availability.hora_inicio),
        apply=_apply_availability,
    )
)
router.include_router(
    crud_router("posts", m.Post, s.PostIn, s.PostOut, (m.Post.fecha.desc(),), apply=_apply_post)
)
router.include_router(
    crud_router(
        "appointments",
        m.Appointment,
        s.AppointmentIn,
        s.AppointmentOut,
        (m.Appointment.fecha_hora.desc(),),
        apply=_apply_appointment,
        on_saved=_appointment_saved,
    )
)


# --- Auditoría (solo lectura) ---
@router.get("/audit", response_model=list[s.AuditOut], tags=["admin:audit"])
def audit_list(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return db.scalars(select(m.AuditLog).order_by(m.AuditLog.id.desc()).limit(limit)).all()


# --- Media (subida de imágenes) ---
# El tipo se detecta por el CONTENIDO con Pillow (no por extensión ni Content-Type del cliente).
FORMATOS = {"PNG": ("image/png", ".png"), "JPEG": ("image/jpeg", ".jpg"), "WEBP": ("image/webp", ".webp"), "GIF": ("image/gif", ".gif")}
MAX_PIXELES = 40_000_000


def detectar_imagen(data: bytes) -> tuple[str, str]:
    """Devuelve (content_type, extensión) o lanza 415 si no es una imagen válida permitida."""
    Image.MAX_IMAGE_PIXELS = MAX_PIXELES
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as img:
                fmt = img.format
                img.verify()
            with Image.open(io.BytesIO(data)) as img:  # verify() invalida el objeto; se reabre para cargar
                if img.width * img.height > MAX_PIXELES:
                    raise HTTPException(415, "Imagen demasiado grande en píxeles")
                img.load()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(415, "El archivo no es una imagen válida")
    if fmt not in FORMATOS:
        raise HTTPException(415, "Formato no permitido. Usa PNG, JPEG, WEBP o GIF")
    return FORMATOS[fmt]


def _ruta_segura(nombre: str):
    base = get_settings().UPLOAD_DIR.resolve()
    ruta = (base / nombre).resolve()
    if not ruta.is_relative_to(base) or ruta == base:
        raise HTTPException(400, "Ruta inválida")
    return ruta


def _remove_file(obj: m.Media) -> None:
    _ruta_segura(obj.archivo).unlink(missing_ok=True)


media = crud_router(
    "media",
    m.Media,
    s.MediaIn,
    s.MediaOut,
    (m.Media.creado.desc(),),
    allow_create=False,
    on_delete=_remove_file,
)


@media.post("/upload", response_model=s.MediaOut, status_code=201)
async def upload_media(
    request: Request,
    archivo: UploadFile = File(...),
    uso: str = Form("", max_length=100, pattern=r"^[a-z0-9_-]*$"),
    db: Session = Depends(get_db),
    usuario: str = Depends(require_admin),
):
    cfg = get_settings()
    limite = cfg.MAX_UPLOAD_MB * 1024 * 1024
    data = await archivo.read(limite + 1)
    if len(data) > limite:
        raise HTTPException(413, f"Máximo {cfg.MAX_UPLOAD_MB} MB")
    if not data:
        raise HTTPException(422, "Archivo vacío")
    tipo, ext = detectar_imagen(data)

    cfg.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex}{ext}"  # nombre aleatorio: nunca se usa el nombre del cliente
    _ruta_segura(nombre).write_bytes(data)

    obj = m.Media(archivo=nombre, tipo=tipo, uso=uso)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    audit(db, request, usuario, "subir", "media", obj.id, f"uso={uso} tipo={tipo}")
    return obj


router.include_router(media)
