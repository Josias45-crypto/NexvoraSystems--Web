"""Reconstrucción del sitio (fase 6): `npm run build` (Vite + pre-renderizado) en segundo plano.

El build se genera en `frontend/dist-build` y, solo si termina bien, reemplaza a `frontend/dist`;
si falla, el sitio anterior sigue sirviéndose. Un bloqueo evita dos builds a la vez (un solo worker)."""

import json
import logging
import os
import shutil
import subprocess
import threading
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from .config import get_settings

log = logging.getLogger("nexvora.sitebuild")
_lock = threading.Lock()
_estado: dict = {"estado": "inactivo"}  # inactivo | construyendo | ok | error
TIMEOUT_SEG = 15 * 60


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dist_dir() -> Path:
    return get_settings().FRONTEND_DIR / "dist"


def build_listo() -> bool:
    return (dist_dir() / "200.html").is_file()


def construyendo() -> bool:
    return _lock.locked()


def _guardar(e: dict) -> None:
    global _estado
    _estado = e
    try:
        f = get_settings().BUILD_STATE_FILE
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")
        tmp.replace(f)
    except OSError as ex:
        log.warning("No se pudo guardar el estado del build: %s", ex)


def estado() -> dict:
    """Estado actual; tras un reinicio se recupera el último guardado en disco."""
    e = dict(_estado)
    if e["estado"] == "inactivo":
        try:
            e = json.loads(get_settings().BUILD_STATE_FILE.read_text(encoding="utf-8"))
            if e.get("estado") == "construyendo":  # el proceso murió a mitad de un build
                e = {**e, "estado": "error", "mensaje": "El build se interrumpió (reinicio del servidor)."}
        except (OSError, ValueError):
            pass
    e["construyendo"] = construyendo()
    e["sitio_listo"] = build_listo()
    return e


def _esperar_api(url: str, segundos: int = 90) -> bool:
    limite = time.monotonic() + segundos
    while time.monotonic() < limite:
        try:
            with urllib.request.urlopen(url.rstrip("/") + "/api/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except OSError:
            time.sleep(1)
    return False


def _entorno(cfg, salida: Path) -> dict:
    """Entorno mínimo para el build: nada de secretos del backend (JWT, claves de IA, Telegram…)."""
    env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "TZ", "PRERENDER_CHROME", "PRERENDER_NO_SANDBOX") if k in os.environ}
    env.update(
        BACKEND_URL=cfg.BUILD_BACKEND_URL,
        VITE_SITE_URL=cfg.SITE_URL,
        DIST_DIR=str(salida),
        CI="1",
    )
    return env


def _publicar(salida: Path, destino: Path) -> None:
    viejo = destino.with_name(destino.name + "-old")
    shutil.rmtree(viejo, ignore_errors=True)
    if destino.exists():
        destino.rename(viejo)
    salida.rename(destino)
    shutil.rmtree(viejo, ignore_errors=True)


def _ejecutar(origen: str) -> None:
    cfg = get_settings()
    inicio = time.monotonic()
    e0 = {"estado": "construyendo", "origen": origen, "inicio": _ahora()}
    _guardar(e0)
    salida = cfg.FRONTEND_DIR / "dist-build"
    try:
        if not (cfg.FRONTEND_DIR / "package.json").is_file():
            raise RuntimeError("No se encontró el frontend en el servidor.")
        if shutil.which("npm") is None:
            raise RuntimeError("Node.js/npm no está disponible en el servidor.")
        if not _esperar_api(cfg.BUILD_BACKEND_URL):
            raise RuntimeError("La API no respondió a tiempo para pre-renderizar.")
        shutil.rmtree(salida, ignore_errors=True)
        r = subprocess.run(
            ["npm", "run", "build"],
            cwd=cfg.FRONTEND_DIR,
            env=_entorno(cfg, salida),
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SEG,
        )
        cola = "\n".join(((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-25:])[-3000:]
        if r.returncode != 0 or not (salida / "200.html").is_file():
            raise RuntimeError(f"El build terminó con error (código {r.returncode}).\n{cola}")
        _publicar(salida, dist_dir())
        _guardar({**e0, "estado": "ok", "fin": _ahora(), "segundos": round(time.monotonic() - inicio), "mensaje": "Sitio reconstruido.", "detalle": cola})
        log.info("Sitio reconstruido en %ss", round(time.monotonic() - inicio))
    except subprocess.TimeoutExpired:
        _guardar({**e0, "estado": "error", "fin": _ahora(), "mensaje": "El build tardó demasiado y se canceló."})
        log.error("Build del sitio: timeout")
    except Exception as ex:  # noqa: BLE001
        msg = str(ex) or type(ex).__name__
        _guardar({**e0, "estado": "error", "fin": _ahora(), "segundos": round(time.monotonic() - inicio), "mensaje": msg[:3500]})
        log.error("Build del sitio falló: %s", msg.splitlines()[0])
    finally:
        shutil.rmtree(salida, ignore_errors=True)


def iniciar(origen: str = "panel") -> bool:
    """Lanza el build en un hilo. False si ya hay uno en curso."""
    if not _lock.acquire(blocking=False):
        return False

    def tarea() -> None:
        try:
            _ejecutar(origen)
        finally:
            _lock.release()

    threading.Thread(target=tarea, name="sitebuild", daemon=True).start()
    return True


def build_al_arrancar() -> None:
    cfg = get_settings()
    if cfg.BUILD_ON_START and not build_listo():
        log.info("No hay build del sitio: se genera ahora en segundo plano.")
        iniciar("arranque")
