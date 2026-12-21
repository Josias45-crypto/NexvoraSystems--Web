import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from .. import schemas as s
from ..auth import require_admin
from ..config import get_settings
from ..database import get_db
from .crud import crud_router

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])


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


router.include_router(crud_router("settings", m.Setting, s.SettingIn, s.SettingOut, (m.Setting.clave,)))
router.include_router(
    crud_router("services", m.Service, s.ServiceIn, s.ServiceOut, (m.Service.orden,))
)
router.include_router(
    crud_router("extras", m.Extra, s.ExtraIn, s.ExtraOut, (m.Extra.nombre,), apply=_apply_extra)
)
router.include_router(
    crud_router(
        "complexity-levels",
        m.ComplexityLevel,
        s.ComplexityIn,
        s.ComplexityOut,
        (m.ComplexityLevel.multiplicador,),
    )
)
router.include_router(
    crud_router(
        "knowledge",
        m.KnowledgeEntry,
        s.KnowledgeIn,
        s.KnowledgeOut,
        (m.KnowledgeEntry.categoria, m.KnowledgeEntry.orden),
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
def _apply_post(obj: m.Post, data: dict, db: Session) -> None:
    if data.get("imagen_id") is not None and db.get(m.Media, data["imagen_id"]) is None:
        raise HTTPException(422, "imagen_id no existe")
    if "fecha" in data and data["fecha"] is None:
        data.pop("fecha")  # vacío = se mantiene (o ahora, al crear)
    for k, v in data.items():
        setattr(obj, k, v)


router.include_router(
    crud_router(
        "posts",
        m.Post,
        s.PostIn,
        s.PostOut,
        (m.Post.fecha.desc(),),
        apply=_apply_post,
    )
)
router.include_router(
    crud_router(
        "appointments",
        m.Appointment,
        s.AppointmentIn,
        s.AppointmentOut,
        (m.Appointment.fecha_hora.desc(),),
    )
)


# --- Media (subida de imágenes) ---
ALLOWED_IMAGES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
_MAGIC = {
    "image/png": (b"\x89PNG",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/webp": (b"RIFF",),
    "image/gif": (b"GIF87a", b"GIF89a"),
}

def _remove_file(obj: m.Media) -> None:
    (get_settings().UPLOAD_DIR / obj.archivo).unlink(missing_ok=True)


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
    archivo: UploadFile = File(...),
    uso: str = Form(""),
    db: Session = Depends(get_db),
):
    cfg = get_settings()
    ext = ALLOWED_IMAGES.get(archivo.content_type or "")
    if not ext:
        raise HTTPException(415, f"Tipo no permitido. Usa: {', '.join(ALLOWED_IMAGES)}")
    data = await archivo.read(cfg.MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(data) > cfg.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Máximo {cfg.MAX_UPLOAD_MB} MB")
    magic = _MAGIC.get(archivo.content_type)
    if magic and not data.startswith(magic):
        raise HTTPException(415, "El contenido no coincide con el tipo de imagen")

    cfg.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex}{ext}"
    (cfg.UPLOAD_DIR / nombre).write_bytes(data)

    obj = m.Media(archivo=nombre, tipo=archivo.content_type, uso=uso)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


router.include_router(media)
