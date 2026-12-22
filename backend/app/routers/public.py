from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from starlette.background import BackgroundTask

from .. import alertas
from .. import models as m
from .. import schemas as s
from ..audit import audit
from ..auth import COOKIE_NAME, create_session, verify_credentials
from ..config import get_settings
from ..database import get_db
from ..quote_service import QuoteError, estimar, setting_map
from ..security import CSRF_COOKIE, client_ip, login_guard, rate_limit

router = APIRouter(prefix="/api")

# Prefijos de Setting que se exponen en la web pública.
PUBLIC_PREFIXES = ("empresa_", "contacto_", "horario_", "fundador_", "texto_")


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/public/site")
def public_site(db: Session = Depends(get_db)):
    cfg = setting_map(db)
    grupos: dict[str, dict[str, str]] = {}
    for clave, valor in cfg.items():
        for pref in PUBLIC_PREFIXES:
            if clave.startswith(pref):
                grupos.setdefault(pref.rstrip("_"), {})[clave.removeprefix(pref)] = valor
    foto = db.scalars(
        select(m.Media).where(m.Media.uso == "foto_perfil").order_by(m.Media.id.desc())
    ).first()
    fundador = grupos.get("fundador", {})
    fundador["foto_url"] = foto.url if foto else None

    servicios = db.scalars(
        select(m.Service).where(m.Service.activo.is_(True)).order_by(m.Service.orden, m.Service.id)
    ).all()
    productos = db.scalars(
        select(m.Product).where(m.Product.activo.is_(True)).order_by(m.Product.orden, m.Product.id)
    ).all()
    # Imágenes de productos: Media con uso "producto_<slug>" (la primera es la portada).
    por_producto: dict[str, list[str]] = {}
    for im in db.scalars(select(m.Media).where(m.Media.uso.like("producto\\_%", escape="\\")).order_by(m.Media.id)):
        por_producto.setdefault(im.uso.removeprefix("producto_"), []).append(im.url)
    # Imagen de portada de cada servicio: la primera con uso "servicio_<slug>"; si no, la del producto homónimo.
    portada: dict[str, str] = {}
    for im in db.scalars(select(m.Media).where(m.Media.uso.like("servicio\\_%", escape="\\")).order_by(m.Media.id)):
        portada.setdefault(im.uso.removeprefix("servicio_"), im.url)
    banner = db.scalars(
        select(m.Media).where(m.Media.uso == "banner_servicios").order_by(m.Media.id.desc())
    ).first()
    # Portadas de página (portada_<página>), fondos (fondo_<zona>) y tarjetas de problemas (problema_<slug>):
    # gana la imagen más reciente de cada uso.
    ranuras: dict[str, str] = {}
    filtro = or_(*[m.Media.uso.like(f"{pref}\\_%", escape="\\") for pref in ("portada", "fondo", "problema")])
    for im in db.scalars(select(m.Media).where(filtro).order_by(m.Media.id)):
        ranuras[im.uso] = im.url
    return {
        "banner_servicios": banner.url if banner else None,
        "portadas": {k: v for k, v in ranuras.items() if not k.startswith("problema_")},
        "problemas_imagenes": {k.removeprefix("problema_"): v for k, v in ranuras.items() if k.startswith("problema_")},
        "empresa": grupos.get("empresa", {}),
        "contacto": grupos.get("contacto", {}),
        "horario": grupos.get("horario", {}),
        "textos": grupos.get("texto", {}),
        "fundador": fundador,
        "servicios": [
            {
                **s.ServiceOut.model_validate(x).model_dump(),
                "imagen": portada.get(x.slug) or (por_producto.get(x.slug) or [None])[0],
            }
            for x in servicios
        ],
        "productos": [
            {**s.ProductOut.model_validate(x).model_dump(), "imagenes": por_producto.get(x.slug, [])}
            for x in productos
        ],
    }


@router.get("/public/services/{slug}", response_model=s.ServicePublic)
def public_service(slug: str = Path(max_length=150), db: Session = Depends(get_db)):
    servicio = db.scalars(
        select(m.Service).where(m.Service.slug == slug, m.Service.activo.is_(True))
    ).first()
    if servicio is None:
        raise HTTPException(404, "Servicio no encontrado")
    # Extras aplicables: los vinculados al servicio o los que no tienen servicios (= todos).
    extras = [
        e
        for e in db.scalars(select(m.Extra).order_by(m.Extra.precio, m.Extra.nombre))
        if not e.servicios or servicio in e.servicios
    ]
    # Imágenes del servicio: Media con uso "servicio_<slug>".
    imagenes = db.scalars(
        select(m.Media).where(m.Media.uso == f"servicio_{slug}").order_by(m.Media.id)
    ).all()
    if not imagenes:  # sin galería propia: las del producto con el mismo slug (producto_<slug>)
        imagenes = db.scalars(
            select(m.Media).where(m.Media.uso == f"producto_{slug}").order_by(m.Media.id)
        ).all()
    data = s.ServiceOut.model_validate(servicio).model_dump()
    return s.ServicePublic(
        **data,
        extras=[s.ExtraPublic.model_validate(e) for e in extras],
        imagenes=[i.url for i in imagenes],
    )


def _posts_publicados():
    return select(m.Post).where(m.Post.publicado.is_(True))


@router.get("/public/posts", response_model=s.PostPage)
def public_posts(
    page: int = Query(1, ge=1),
    size: int = Query(9, ge=1, le=50),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(_posts_publicados().subquery())) or 0
    items = db.scalars(
        _posts_publicados()
        .order_by(m.Post.fecha.desc(), m.Post.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).all()
    return s.PostPage(
        items=[s.PostSummary.model_validate(p) for p in items],
        total=total,
        page=page,
        size=size,
        pages=max(1, -(-total // size)),
    )


@router.get("/public/posts/{slug}", response_model=s.PostPublic)
def public_post(slug: str = Path(max_length=200), db: Session = Depends(get_db)):
    post = db.scalars(_posts_publicados().where(m.Post.slug == slug)).first()
    if post is None:
        raise HTTPException(404, "Novedad no encontrada")
    return post


def _quote_limit(request: Request) -> None:
    rate_limit("quote", get_settings().QUOTE_RATE_POR_MIN, 60)(request)


@router.post("/quote/estimate", response_model=s.QuoteOut, dependencies=[Depends(_quote_limit)])
def quote_estimate(body: s.QuoteIn, db: Session = Depends(get_db)):
    try:
        return estimar(db, body.servicio, body.extras, body.complejidad)
    except QuoteError as e:
        raise HTTPException(e.status, str(e))


# --- Auth admin ---
CREDENCIALES_INVALIDAS = "Usuario o contraseña incorrectos"


@router.post("/auth/login")
def login(
    body: s.LoginIn,
    request: Request,
    response: Response,
    tareas: BackgroundTasks,
    db: Session = Depends(get_db),
):
    ip = client_ip(request)
    espera, cuentas = login_guard.reservar(ip, body.usuario)
    if espera:
        raise HTTPException(
            429,
            f"Demasiados intentos. Intenta de nuevo en {max(1, round(espera / 60))} min.",
            headers={"Retry-After": str(espera)},
        )
    intentos = max(cuentas.values())
    if not verify_credentials(body.usuario, body.password):
        aviso = BackgroundTask(alertas.bloqueo, ip, intentos) if login_guard.fallo(cuentas) else None
        # Solo se registra el usuario intentado (recortado), nunca la contraseña.
        audit(db, request, body.usuario[:50], "login_fallido", "auth")
        # Se devuelve (no se lanza) para que el aviso salga después de responder.
        return JSONResponse({"detail": CREDENCIALES_INVALIDAS}, status_code=401, background=aviso)

    login_guard.exito(ip, body.usuario)
    conocida = db.scalars(
        select(m.AuditLog.id).where(m.AuditLog.accion == "login_ok", m.AuditLog.ip == ip).limit(1)
    ).first()
    if conocida is None:
        tareas.add_task(alertas.ip_nueva, ip, intentos)
    audit(db, request, body.usuario, "login_ok", "auth")
    cfg = get_settings()
    token, csrf = create_session(body.usuario)
    comunes = dict(secure=cfg.cookie_secure, samesite="strict", max_age=cfg.sesion_horas * 3600, path="/")
    response.set_cookie(COOKIE_NAME, token, httponly=True, **comunes)
    # Cookie legible por el frontend para enviar X-CSRF-Token (double submit; también va firmado en el JWT).
    response.set_cookie(CSRF_COOKIE, csrf, httponly=False, **comunes)
    return {"ok": True, "usuario": body.usuario}


@router.post("/auth/logout")
def logout(response: Response):
    cfg = get_settings()
    for nombre in (COOKIE_NAME, CSRF_COOKIE):
        response.delete_cookie(nombre, path="/", secure=cfg.cookie_secure, samesite="strict")
    return {"ok": True}
