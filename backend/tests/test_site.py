"""Fase 6: IP real tras el túnel, CSP en todas las respuestas, servidor del sitio y botón de reconstrucción."""

import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from app import config, security, sitebuild
from app.routers.site import resolver


def _req(peer, **headers):
    return SimpleNamespace(client=SimpleNamespace(host=peer), headers={k.replace("_", "-"): v for k, v in headers.items()})


@pytest.fixture
def confiar(monkeypatch):
    monkeypatch.setattr(security, "get_settings", lambda: SimpleNamespace(TRUST_PROXY_HEADERS=True))


# --- client_ip ---


def test_ip_sin_confianza_ignora_cabeceras():
    assert security.client_ip(_req("10.0.0.5", cf_connecting_ip="1.2.3.4")) == "10.0.0.5"


def test_ip_cloudflare_tiene_prioridad(confiar):
    r = _req("172.18.0.1", cf_connecting_ip="190.1.2.3", x_forwarded_for="6.6.6.6, 190.1.2.3")
    assert security.client_ip(r) == "190.1.2.3"


def test_ip_xff_toma_la_mas_a_la_derecha(confiar):
    # lo que escribe el cliente va a la izquierda; Cloudflare añade la IP real al final
    assert security.client_ip(_req("127.0.0.1", x_forwarded_for="6.6.6.6, 190.1.2.3")) == "190.1.2.3"


def test_ip_cabecera_invalida_se_ignora(confiar):
    assert security.client_ip(_req("172.18.0.1", cf_connecting_ip="no-es-ip", x_forwarded_for="tampoco")) == "172.18.0.1"


def test_ip_desde_conexion_publica_no_se_confia(confiar):
    assert security.client_ip(_req("8.8.8.8", cf_connecting_ip="1.2.3.4")) == "8.8.8.8"


# --- CSP real como cabecera ---


def test_csp_api_y_sitio(client, monkeypatch, tmp_path):
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "200.html").write_text("<html>spa</html>")
    monkeypatch.setattr(config.get_settings(), "FRONTEND_DIR", tmp_path)
    r = client.get("/api/health")
    assert r.headers["content-security-policy"] == security.API_CSP
    r = client.get("/servicios/nuevo")
    assert r.status_code == 200 and "spa" in r.text
    assert r.headers["content-security-policy"] == security.FRONTEND_CSP
    assert "script-src 'self'" in r.headers["content-security-policy"]
    r = client.get("/ruta-inexistente.js")
    assert r.status_code == 404 and r.headers["content-security-policy"] == security.FRONTEND_CSP


def test_csp_frontend_igual_que_vite():
    vite = (Path(__file__).resolve().parents[2] / "frontend" / "vite.config.js").read_text()
    bloque = re.search(r"const CSP = \[(.*?)\]\.join", vite, re.S).group(1)
    assert "; ".join(re.findall(r"\"([^\"]+)\"", bloque)) == security.FRONTEND_CSP


def test_admin_noindex(client, monkeypatch, tmp_path):
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "200.html").write_text("x")
    monkeypatch.setattr(config.get_settings(), "FRONTEND_DIR", tmp_path)
    assert "noindex" in client.get("/admin").headers["x-robots-tag"]


# --- Servidor del sitio ---


def test_resolver(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "a.js").write_text("1")
    (tmp_path / "servicios" / "bot").mkdir(parents=True)
    (tmp_path / "servicios" / "bot" / "index.html").write_text("bot")
    (tmp_path / "200.html").write_text("spa")
    (tmp_path.parent / "secreto.txt").write_text("no")
    assert resolver(tmp_path, "assets/a.js") == (tmp_path.resolve() / "assets" / "a.js", False)
    assert resolver(tmp_path, "servicios/bot")[0].name == "index.html"
    assert resolver(tmp_path, "servicios/bot/")[0].name == "index.html"
    assert resolver(tmp_path, "novedades/nueva") == (tmp_path.resolve() / "200.html", True)
    assert resolver(tmp_path, "assets/falta.js") is None
    assert resolver(tmp_path, "../secreto.txt") is None
    assert resolver(tmp_path, "..%2fsecreto.txt") is None


def test_sitio_api_desconocida_404_json(client):
    r = client.get("/api/no-existe")
    assert r.status_code == 404 and r.headers["content-type"].startswith("application/json")


def test_sitio_sin_build_404_y_503_si_construye(client, monkeypatch, tmp_path):
    monkeypatch.setattr(config.get_settings(), "FRONTEND_DIR", tmp_path)
    assert client.get("/").status_code == 404
    monkeypatch.setattr(sitebuild, "construyendo", lambda: True)
    r = client.get("/")
    assert r.status_code == 503 and r.headers["retry-after"]


def test_sitio_no_sale_de_dist(client, monkeypatch, tmp_path):
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "200.html").write_text("spa")
    (tmp_path / "secreto.txt").write_text("SECRETO")
    monkeypatch.setattr(config.get_settings(), "FRONTEND_DIR", tmp_path)
    for ruta in ("/../secreto.txt", "/%2e%2e/secreto.txt", "/..%2fsecreto.txt"):
        assert "SECRETO" not in client.get(ruta).text


# --- Reconstrucción ---


def test_build_requiere_sesion_y_csrf(client, admin):
    c, csrf = admin
    assert c.post("/api/admin/site/build", json={}).status_code in (401, 403)  # sin cabecera CSRF
    r = c.get("/api/admin/site/build")
    assert r.status_code == 200 and "sitio_listo" in r.json()


def test_build_dispara_y_bloquea(admin, monkeypatch):
    c, csrf = admin
    llamadas = []
    monkeypatch.setattr(sitebuild, "iniciar", lambda origen="panel": llamadas.append(origen) or True)
    assert c.post("/api/admin/site/build", json={}, headers=csrf).status_code == 202
    assert llamadas == ["panel"]
    monkeypatch.setattr(sitebuild, "iniciar", lambda origen="panel": False)
    assert c.post("/api/admin/site/build", json={}, headers=csrf).status_code == 409


def test_bloqueo_real_un_solo_build(monkeypatch, tmp_path):
    import threading

    soltar = threading.Event()
    monkeypatch.setattr(sitebuild, "_ejecutar", lambda origen: soltar.wait(5))
    assert sitebuild.iniciar("t") is True
    assert sitebuild.construyendo()
    assert sitebuild.iniciar("t") is False
    soltar.set()
    for _ in range(100):
        if not sitebuild.construyendo():
            break
        threading.Event().wait(0.05)
    assert not sitebuild.construyendo()


def test_build_error_sin_npm_deja_estado(monkeypatch, tmp_path):
    cfg = config.get_settings()
    monkeypatch.setattr(cfg, "FRONTEND_DIR", tmp_path)
    monkeypatch.setattr(cfg, "BUILD_STATE_FILE", tmp_path / "estado.json")
    sitebuild._ejecutar("test")
    e = sitebuild.estado()
    assert e["estado"] == "error" and "frontend" in e["mensaje"] and e["fin"]
    assert (tmp_path / "estado.json").is_file()


def test_build_publica_solo_si_termina_bien(monkeypatch, tmp_path):
    cfg = config.get_settings()
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "200.html").write_text("viejo")
    monkeypatch.setattr(cfg, "FRONTEND_DIR", tmp_path)
    monkeypatch.setattr(cfg, "BUILD_STATE_FILE", tmp_path / "estado.json")
    monkeypatch.setattr(sitebuild, "_esperar_api", lambda *a, **k: True)
    monkeypatch.setattr(sitebuild.shutil, "which", lambda n: "/usr/bin/npm")

    def falla(*a, **k):
        return SimpleNamespace(returncode=1, stdout="", stderr="boom")

    monkeypatch.setattr(sitebuild.subprocess, "run", falla)
    sitebuild._ejecutar("test")
    assert sitebuild.estado()["estado"] == "error"
    assert (tmp_path / "dist" / "200.html").read_text() == "viejo"  # el sitio anterior sigue

    def bien(cmd, cwd, env, **k):
        out = Path(env["DIST_DIR"])
        out.mkdir()
        (out / "200.html").write_text("nuevo")
        assert "JWT_SECRET" not in env and "ADMIN_PASSWORD" not in env
        return SimpleNamespace(returncode=0, stdout="ok", stderr="")

    monkeypatch.setattr(sitebuild.subprocess, "run", bien)
    sitebuild._ejecutar("test")
    assert sitebuild.estado()["estado"] == "ok"
    assert (tmp_path / "dist" / "200.html").read_text() == "nuevo"
    assert not (tmp_path / "dist-build").exists() and not (tmp_path / "dist-old").exists()
