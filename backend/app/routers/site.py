"""Sirve el frontend (frontend/dist) desde FastAPI: archivos, carpetas pre-renderizadas y 200.html de respaldo."""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response

from .. import sitebuild

router = APIRouter(include_in_schema=False)

NO_CACHE = "no-cache"
# Rutas antiguas (VendeMás pasó a llamarse BoticaSalud): redirección permanente.
REDIRECCIONES = {
    "productos/vendemas": "/productos/boticasalud",
    "servicios/vendemas": "/productos/boticasalud",
}
EN_CONSTRUCCION = (
    "<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='robots' content='noindex'>"
    "<meta name='viewport' content='width=device-width,initial-scale=1'><title>Nexvora Systems</title></head>"
    "<body style='font-family:system-ui,sans-serif;text-align:center;padding:4rem 1rem'>"
    "<h1>Estamos preparando el sitio</h1><p>Vuelve a intentar en un par de minutos.</p></body></html>"
)


def resolver(raiz: Path, ruta: str) -> tuple[Path, bool] | None:
    """(archivo, es_respaldo). None = no existe (ruta con extensión o fuera de la raíz)."""
    raiz = raiz.resolve()
    rel = ruta.lstrip("/")
    destino = (raiz / rel).resolve()
    if destino != raiz and raiz not in destino.parents:
        return None  # intento de salir de dist/
    if destino.is_file():
        return destino, False
    if destino.is_dir() and (destino / "index.html").is_file():
        return destino / "index.html", False
    if "." in Path(rel).name:  # /assets/x.js inexistente: 404 real, no HTML
        return None
    return raiz / "200.html", True  # rutas de la SPA (/admin, novedades nuevas, 404 del cliente)


def _cache(archivo: Path, raiz: Path) -> str:
    rel = archivo.relative_to(raiz.resolve()).parts
    if rel[0] == "assets":  # nombres con hash de contenido
        return "public, max-age=31536000, immutable"
    if archivo.suffix == ".html":
        return NO_CACHE
    return "public, max-age=3600"


@router.get("/{ruta:path}")
@router.head("/{ruta:path}")
def sitio(ruta: str, request: Request):
    if ruta.startswith(("api/", "uploads/")) or ruta in ("api", "uploads"):
        return JSONResponse({"detail": "Not Found"}, status_code=404)
    destino = REDIRECCIONES.get(ruta.strip("/").lower())
    if destino:
        return RedirectResponse(destino, status_code=301)
    raiz = sitebuild.dist_dir()
    if not sitebuild.build_listo():
        if sitebuild.construyendo():
            return HTMLResponse(EN_CONSTRUCCION, status_code=503, headers={"Retry-After": "60", "Cache-Control": "no-store"})
        return JSONResponse({"detail": "Not Found"}, status_code=404)
    r = resolver(raiz, ruta)
    if r is None:
        return Response(status_code=404, headers={"Cache-Control": NO_CACHE})
    archivo, respaldo = r
    return FileResponse(archivo, headers={"Cache-Control": NO_CACHE if respaldo else _cache(archivo, raiz)})
