from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models as m
from .. import schemas as s
from ..audit import audit
from ..auth import COOKIE_NAME, create_session, verify_credentials
from ..config import get_settings
from ..database import get_db
from ..quote import calcular_rango
from ..security import CSRF_COOKIE, client_ip, login_guard, rate_limit

router = APIRouter(prefix="/api")

# Prefijos de Setting que se exponen en la web pública.
PUBLIC_PREFIXES = ("empresa_", "contacto_", "horario_", "fundador_", "texto_")


def setting_map(db: Session) -> dict[str, str]:
    return {x.clave: x.valor for x in db.scalars(select(m.Setting))}


def _as_bool(v: str | None) -> bool:
    return (v or "").strip().lower() in ("1", "true", "si", "sí", "yes")


def _as_float(v: str | None, default: float) -> float:
    try:
        return float(v) if v not in (None, "") else default
    except ValueError:
        return default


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
    return {
        "empresa": grupos.get("empresa", {}),
        "contacto": grupos.get("contacto", {}),
        "horario": grupos.get("horario", {}),
        "textos": grupos.get("texto", {}),
        "fundador": fundador,
        "servicios": [s.ServiceOut.model_validate(x).model_dump() for x in servicios],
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
    servicio = db.scalars(
        select(m.Service).where(m.Service.slug == body.servicio, m.Service.activo.is_(True))
    ).first()
    if servicio is None:
        raise HTTPException(404, "Servicio no encontrado")
    if servicio.precio_unico is None:
        raise HTTPException(422, "Este servicio no tiene precio base para cotizar")

    if isinstance(body.complejidad, int) or str(body.complejidad).isdigit():
        nivel = db.get(m.ComplexityLevel, int(body.complejidad))
    else:
        nivel = db.scalars(
            select(m.ComplexityLevel).where(func.lower(m.ComplexityLevel.nombre) == str(body.complejidad).lower())
        ).first()
    if nivel is None:
        raise HTTPException(404, "Nivel de complejidad no encontrado")

    ids = list(dict.fromkeys(body.extras))
    extras = db.scalars(select(m.Extra).where(m.Extra.id.in_(ids))).all() if ids else []
    if len(extras) != len(ids):
        raise HTTPException(404, "Algún extra no existe")
    for e in extras:
        if e.servicios and servicio not in e.servicios:
            raise HTTPException(422, f"El extra '{e.nombre}' no aplica a {servicio.nombre}")

    cfg = setting_map(db)
    porcentaje = _as_float(cfg.get("rango_porcentaje"), 15)
    rango = calcular_rango(servicio.precio_unico, [e.precio for e in extras], nivel.multiplicador, porcentaje)

    lanzamiento = None
    if _as_bool(cfg.get("precio_lanzamiento_activo")):
        desc = _as_float(cfg.get("precio_lanzamiento_descuento"), 0)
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


# --- Auth admin ---
CREDENCIALES_INVALIDAS = "Credenciales inválidas"


@router.post("/auth/login")
def login(body: s.LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = client_ip(request)
    espera = login_guard.segundos_bloqueo(ip)
    if espera:
        raise HTTPException(
            429,
            f"Demasiados intentos. Intenta de nuevo en {max(1, round(espera / 60))} min.",
            headers={"Retry-After": str(espera)},
        )
    if not verify_credentials(body.usuario, body.password):
        login_guard.registrar_fallo(ip)
        # Solo se registra el usuario intentado (recortado), nunca la contraseña.
        audit(db, request, body.usuario[:50], "login_fallido", "auth")
        raise HTTPException(401, CREDENCIALES_INVALIDAS)

    login_guard.registrar_exito(ip)
    audit(db, request, body.usuario, "login_ok", "auth")
    cfg = get_settings()
    token, csrf = create_session(body.usuario)
    comunes = dict(secure=cfg.cookie_secure, samesite="strict", max_age=cfg.JWT_EXPIRE_HOURS * 3600, path="/")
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
