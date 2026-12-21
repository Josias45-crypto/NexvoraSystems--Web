import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .auth import check_config, require_admin
from .config import get_settings
from . import scheduler, sitebuild
from .database import init_db
from .routers import admin, chat, public, site
from .security import SecurityHeadersMiddleware

settings = get_settings()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("nexvora")
logging.getLogger("httpx").setLevel(logging.WARNING)  # su log INFO incluye la URL (con el token de Telegram)


@asynccontextmanager
async def lifespan(_: FastAPI):
    check_config()
    init_db()
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    scheduler.iniciar()
    sitebuild.build_al_arrancar()
    try:
        yield
    finally:
        scheduler.detener()


prod = settings.is_production
app = FastAPI(
    title="Nexvora Systems API",
    version="0.5.0",
    lifespan=lifespan,
    # En producción no se exponen la documentación ni el esquema.
    docs_url=None if prod else "/docs",
    redoc_url=None if prod else "/redoc",
    openapi_url=None if prod else "/openapi.json",
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # nunca "*"
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    # No se devuelve el valor enviado ("input"): podría contener contraseñas.
    errores = [
        {"campo": ".".join(str(x) for x in e.get("loc", ()) if x != "body"), "mensaje": e.get("msg", "")}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": "Datos inválidos", "errores": errores})


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    # Traza solo en el log del servidor; al cliente, mensaje genérico.
    log.exception("Error no controlado en %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})


app.include_router(public.router)
app.include_router(chat.router)
app.include_router(admin.router)


@app.get("/api/auth/me", tags=["auth"])
def me(usuario: str = Depends(require_admin)):
    return {"usuario": usuario}


settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# StaticFiles solo sirve archivos (nunca ejecuta) y fija Content-Type por extensión;
# la extensión la decide el servidor según el contenido real validado con Pillow.
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Al final: el sitio (frontend/dist) responde todo lo que no sea /api ni /uploads.
app.include_router(site.router)
