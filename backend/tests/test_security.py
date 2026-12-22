import io
import re

import pytest
from PIL import Image

from app import models as m
from app.database import SessionLocal
from app.main import app
from app.security import login_guard, public_limiter
from conftest import PASSWORD, USUARIO

# --- Autorización: todas las rutas admin exigen sesión ---


def _admin_routes():
    # Se enumera desde el esquema OpenAPI (incluye todos los routers montados).
    for path, ops in app.openapi()["paths"].items():
        if path.startswith("/api/admin"):
            for method in sorted(ops):
                yield method.upper(), re.sub(r"\{[^}]+\}", "1", path)


ADMIN_ROUTES = list(_admin_routes())


def test_hay_rutas_admin():
    assert len(ADMIN_ROUTES) >= 45


@pytest.mark.parametrize("method,path", ADMIN_ROUTES)
def test_admin_sin_sesion_401(client, method, path):
    r = client.request(method, path, json={})
    assert r.status_code == 401, (method, path, r.status_code)


def test_me_sin_sesion_401(client):
    assert client.get("/api/auth/me").status_code == 401


def test_token_falso_401(client):
    client.cookies.set("nexvora_admin", "eyJhbGciOiJIUzI1NiJ9.e30.firma-falsa")
    assert client.get("/api/admin/services").status_code == 401


# --- Login: mensaje genérico, rate limit y bloqueo ---


def test_login_mensaje_generico(client):
    a = client.post("/api/auth/login", json={"usuario": "noexiste", "password": "x"})
    b = client.post("/api/auth/login", json={"usuario": USUARIO, "password": "incorrecta"})
    assert a.status_code == b.status_code == 401
    assert a.json()["detail"] == b.json()["detail"] == "Usuario o contraseña incorrectos"


def test_login_bloqueo_tras_5_fallos(client):
    for _ in range(5):
        assert client.post("/api/auth/login", json={"usuario": USUARIO, "password": "mal"}).status_code == 401
    # Bloqueado: incluso con la contraseña correcta.
    r = client.post("/api/auth/login", json={"usuario": USUARIO, "password": PASSWORD})
    assert r.status_code == 429
    assert "Retry-After" in r.headers


def test_login_ok_resetea_fallos(client):
    for _ in range(4):
        client.post("/api/auth/login", json={"usuario": USUARIO, "password": "mal"})
    assert client.post("/api/auth/login", json={"usuario": USUARIO, "password": PASSWORD}).status_code == 200
    for _ in range(4):
        assert client.post("/api/auth/login", json={"usuario": USUARIO, "password": "mal"}).status_code == 401


def test_login_cookies_seguras(client):
    r = client.post("/api/auth/login", json={"usuario": USUARIO, "password": PASSWORD})
    cookies = r.headers.get_list("set-cookie")
    sesion = next(c for c in cookies if c.startswith("nexvora_admin="))
    assert "HttpOnly" in sesion and "SameSite=strict" in sesion
    csrf = next(c for c in cookies if c.startswith("nexvora_csrf="))
    assert "HttpOnly" not in csrf


def test_validacion_no_devuelve_password(client):
    r = client.post("/api/auth/login", json={"usuario": "a", "password": "secreto" * 50})
    assert r.status_code == 422
    assert "secreto" not in r.text


def test_rate_limit_cotizacion(client, monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "QUOTE_RATE_POR_MIN", 3)
    body = {"servicio": "landing-page", "extras": [], "complejidad": "Simple"}
    codes = [client.post("/api/quote/estimate", json=body).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200] and codes[3] == 429


# --- CSRF ---


def test_csrf_sin_token_rechazado(admin):
    client, _ = admin
    r = client.post("/api/admin/knowledge", json={"categoria": "x", "titulo": "t", "contenido": "c"})
    assert r.status_code == 403


def test_csrf_token_incorrecto_rechazado(admin):
    client, _ = admin
    r = client.patch("/api/admin/services/1", json={"orden": 1}, headers={"X-CSRF-Token": "otro"})
    assert r.status_code == 403


def test_csrf_con_token_ok_y_get_sin_token(admin):
    client, h = admin
    assert client.get("/api/admin/services").status_code == 200
    r = client.post("/api/admin/knowledge", json={"categoria": "faq", "titulo": "csrf ok", "contenido": "c"}, headers=h)
    assert r.status_code == 201
    assert client.delete(f"/api/admin/knowledge/{r.json()['id']}", headers=h).status_code == 204


# --- Validación estricta ---


def test_campos_desconocidos_rechazados(admin):
    client, h = admin
    r = client.post(
        "/api/admin/knowledge",
        json={"categoria": "faq", "titulo": "t2", "contenido": "c", "es_admin": True},
        headers=h,
    )
    assert r.status_code == 422


def test_patch_no_acepta_null_en_obligatorios(admin):
    client, h = admin
    assert client.patch("/api/admin/services/1", json={"nombre": None}, headers=h).status_code == 422


def test_settings_tipados(admin):
    client, h = admin
    assert client.put("/api/admin/settings", json={"valores": {"rango_porcentaje": "abc"}}, headers=h).status_code == 422
    assert client.put("/api/admin/settings", json={"valores": {"mostrar_igv": "quizas"}}, headers=h).status_code == 422
    assert client.put("/api/admin/settings", json={"valores": {"contacto_correo": "no-es-correo"}}, headers=h).status_code == 422


# --- Subidas ---


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), (37, 99, 235)).save(buf, "PNG")
    return buf.getvalue()


def test_subida_texto_renombrado_png_rechazada(admin):
    client, h = admin
    files = {"archivo": ("foto.png", b"<?php system($_GET['c']); ?> hola", "image/png")}
    assert client.post("/api/admin/media/upload", files=files, headers=h).status_code == 415


def test_subida_cabecera_png_falsa_rechazada(admin):
    client, h = admin
    files = {"archivo": ("x.png", b"\x89PNG\r\n\x1a\n" + b"basura" * 20, "image/png")}
    assert client.post("/api/admin/media/upload", files=files, headers=h).status_code == 415


def test_subida_svg_rechazada(admin):
    client, h = admin
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    files = {"archivo": ("x.svg", svg, "image/svg+xml")}
    assert client.post("/api/admin/media/upload", files=files, headers=h).status_code == 415


def test_subida_valida_nombre_aleatorio_y_tipo_real(admin):
    client, h = admin
    # Extensión y content-type mentirosos: se usa el tipo real (PNG).
    files = {"archivo": ("../../etc/passwd.jpg", _png(), "image/jpeg")}
    r = client.post("/api/admin/media/upload", files=files, data={"uso": "prueba"}, headers=h)
    assert r.status_code == 201, r.text
    d = r.json()
    assert re.fullmatch(r"[0-9a-f]{32}\.png", d["archivo"]) and d["tipo"] == "image/png"
    img = client.get(d["url"])
    assert img.status_code == 200 and img.headers["content-type"] == "image/png"
    assert img.headers["x-content-type-options"] == "nosniff"
    assert "sandbox" in img.headers["content-security-policy"]
    assert client.delete(f"/api/admin/media/{d['id']}", headers=h).status_code == 204


def test_uso_media_invalido(admin):
    client, h = admin
    files = {"archivo": ("a.png", _png(), "image/png")}
    r = client.post("/api/admin/media/upload", files=files, data={"uso": "../x"}, headers=h)
    assert r.status_code == 422


def test_path_traversal_uploads(client):
    assert client.get("/uploads/../app/config.py").status_code == 404
    assert client.get("/uploads/%2e%2e/seed.py").status_code == 404


# --- SQL injection y XSS ---

SQLI = ["' OR '1'='1", "1; DROP TABLE services; --", "\" OR 1=1 --", "admin'--"]
XSS = "<script>alert('xss')</script><img src=x onerror=alert(1)>"


@pytest.mark.parametrize("payload", SQLI)
def test_sqli_en_rutas_publicas(client, payload):
    assert client.get(f"/api/public/services/{payload}").status_code == 404
    assert client.get(f"/api/public/posts/{payload}").status_code == 404
    r = client.post("/api/auth/login", json={"usuario": payload, "password": payload})
    assert r.status_code == 401
    r = client.post("/api/quote/estimate", json={"servicio": "landing-page", "extras": [], "complejidad": payload})
    assert r.status_code == 404
    # La tabla sigue intacta.
    assert len(client.get("/api/public/site").json()["servicios"]) >= 5


def test_sqli_y_xss_se_guardan_como_texto(admin):
    client, h = admin
    titulo = SQLI[1] + " " + XSS
    r = client.post(
        "/api/admin/posts",
        json={"titulo": titulo, "slug": "prueba-inyeccion", "contenido": XSS, "resumen": SQLI[0], "publicado": True},
        headers=h,
    )
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    p = client.get("/api/public/posts/prueba-inyeccion")
    assert p.headers["content-type"].startswith("application/json")
    assert p.json()["titulo"] == titulo and p.json()["contenido"] == XSS
    with SessionLocal() as db:
        assert db.query(m.Service).count() >= 5  # DROP TABLE no se ejecutó
    assert client.delete(f"/api/admin/posts/{pid}", headers=h).status_code == 204


def test_slug_con_inyeccion_rechazado(admin):
    client, h = admin
    r = client.post("/api/admin/posts", json={"titulo": "t", "slug": "x' OR 1=1--"}, headers=h)
    assert r.status_code == 422


# --- Cabeceras, auditoría y CORS ---


def test_cabeceras_seguridad(client):
    r = client.get("/api/health")
    assert r.headers["x-frame-options"] == "DENY"
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "content-security-policy" in r.headers
    assert "referrer-policy" in r.headers and "permissions-policy" in r.headers


def test_cors_no_permite_otros_origenes(client):
    r = client.get("/api/health", headers={"Origin": "https://malicioso.example"})
    assert "access-control-allow-origin" not in r.headers
    r = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_auditoria_registra_login_y_cambios(admin):
    client, h = admin
    client.post("/api/auth/login", json={"usuario": "intruso", "password": "x"})
    client.patch("/api/admin/services/1", json={"orden": 1}, headers=h)
    acciones = {(a["accion"], a["entidad"]) for a in client.get("/api/admin/audit").json()}
    assert ("login_ok", "auth") in acciones and ("login_fallido", "auth") in acciones
    assert ("editar", "services") in acciones
    texto = client.get("/api/admin/audit").text
    assert PASSWORD not in texto


def test_productos_publicos_y_redireccion_vendemas(client):
    prods = client.get("/api/public/site").json()["productos"]
    assert 8 <= len(prods) <= 12
    precios = {p["precio_desde"] for p in prods}
    assert {500, 700, 1000} <= precios
    assert [p["precio_desde"] for p in prods][:3] == [500, 700, 1000]
    assert not any("cumbre" in p["nombre"].lower() for p in prods)
    for viejo in ("/productos/vendemas", "/servicios/vendemas"):
        r = client.get(viejo, follow_redirects=False)
        assert r.status_code == 301 and r.headers["location"] == "/productos/boticasalud"


def test_prompt_incluye_catalogo_sin_plazos(client):
    from app.chat import construir_system_prompt
    from app.database import SessionLocal

    with SessionLocal() as db:
        p = construir_system_prompt(db)
    assert "Página Express" in p and "No incluye" in p and "BoticaSalud" in p and "AuraModa" in p
    assert "Plazo referencial" not in p and "VendeMas" not in p and "Cumbre" not in p


# --- Login blindado ---


def _login(client, usuario=USUARIO, password="mal", ip=None):
    cabeceras = {"CF-Connecting-IP": ip} if ip else {}
    return client.post("/api/auth/login", json={"usuario": usuario, "password": password}, headers=cabeceras)


@pytest.fixture
def tras_proxy(monkeypatch):
    """Simula el túnel: conexión directa privada y la IP real en CF-Connecting-IP."""
    from app import security
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "TRUST_PROXY_HEADERS", True)
    original = security._ip_valida
    monkeypatch.setattr(security, "_ip_valida", lambda v: "127.0.0.1" if v == "testclient" else original(v))


class RedisFalso:
    def __init__(self):
        self.datos, self._cola = {}, []

    def ttl(self, k):
        return self.datos[k][1] if k in self.datos else -2

    def set(self, k, v, ex):
        self.datos[k] = [v, ex]

    def delete(self, *ks):
        for k in ks:
            self.datos.pop(k, None)

    def scan_iter(self, patron):
        return [k for k in self.datos if k.startswith(patron.rstrip("*"))]

    def pipeline(self):
        return self

    def incr(self, k):
        self.datos.setdefault(k, [0, -1])[0] += 1
        self._cola.append(self.datos[k][0])

    def expire(self, k, s):
        self.datos[k][1] = s
        self._cola.append(True)

    def execute(self):
        r, self._cola = self._cola, []
        return r


def test_desbloqueo_pasado_el_tiempo(client, monkeypatch):
    from app import security

    reloj = [1000.0]
    monkeypatch.setattr(security.time, "monotonic", lambda: reloj[0])
    for _ in range(5):
        _login(client)
    assert _login(client, password=PASSWORD).status_code == 429
    reloj[0] += 15 * 60 + 1
    assert _login(client, password=PASSWORD).status_code == 200


def test_bloqueo_por_usuario_y_por_ip(client, tras_proxy):
    for i in range(5):  # mismo usuario, IPs distintas
        assert _login(client, ip=f"203.0.113.{i}").status_code == 401
    assert _login(client, password=PASSWORD, ip="203.0.113.99").status_code == 429
    login_guard.reset()
    for i in range(5):  # misma IP, usuarios distintos
        assert _login(client, usuario=f"u{i}", ip="198.51.100.7").status_code == 401
    assert _login(client, password=PASSWORD, ip="198.51.100.7").status_code == 429
    assert _login(client, password=PASSWORD, ip="198.51.100.8").status_code == 200


def test_bloqueo_con_redis(client, monkeypatch):
    from app import cache

    falso = RedisFalso()
    monkeypatch.setattr(cache, "get_redis", lambda: falso)
    for _ in range(5):
        assert _login(client).status_code == 401
    r = _login(client, password=PASSWORD)
    assert r.status_code == 429 and r.headers["retry-after"] == "900"
    assert any(k.startswith("nexvora:login:b:") for k in falso.datos)
    assert not any(USUARIO in k for k in falso.datos if ":u:" in k)


def test_aviso_de_bloqueo_sin_datos_sensibles(client, tras_proxy, telegram_falso):
    for _ in range(5):
        _login(client, usuario="usuario-escrito", password="clave-escrita", ip="203.0.113.50")
    _login(client, usuario="usuario-escrito", password="clave-escrita", ip="203.0.113.50")
    assert len(telegram_falso) == 1
    aviso = telegram_falso[0]
    assert "IP: 203.0.113.50" in aviso and "Intentos: 5" in aviso and "Hora" in aviso
    assert "usuario-escrito" not in aviso and "clave-escrita" not in aviso


def test_aviso_solo_en_ip_nueva(client, tras_proxy, telegram_falso):
    assert _login(client, password=PASSWORD, ip="192.0.2.33").status_code == 200
    public_limiter.reset()  # que no sea el límite de avisos lo que calle el segundo
    assert _login(client, password=PASSWORD, ip="192.0.2.33").status_code == 200
    assert len(telegram_falso) == 1 and "192.0.2.33" in telegram_falso[0]


# --- JWT y arranque ---


@pytest.mark.parametrize("secreto", ["", "corto", "cambia-este-secreto-por-uno-largo-y-seguro", "a" * 48])
def test_jwt_secret_debil_impide_arrancar(monkeypatch, secreto):
    from app.auth import check_config
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "ENV", "production")
    monkeypatch.setattr(get_settings(), "JWT_SECRET", secreto)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        check_config()


def test_sesion_maximo_12_horas(monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "JWT_EXPIRE_HOURS", 720)
    assert get_settings().sesion_horas == 12


# --- Rutas y caché ---


def test_no_hay_rutas_abiertas_por_error():
    publicas = {"/api/health", "/api/quote/estimate", "/api/auth/login", "/api/auth/logout"}
    protegidas = ("/api/admin/", "/api/public/", "/api/chat/")
    sueltas = {p for p in app.openapi()["paths"] if not p.startswith(protegidas)} - publicas
    assert sueltas == {"/api/auth/me"}  # exige sesión (test_me_sin_sesion_401)


def test_no_store_en_admin_y_api(client):
    for ruta in ("/admin", "/admin/login", "/api/health", "/api/admin/services"):
        r = client.get(ruta)
        assert r.headers["cache-control"] == "no-store", ruta
        assert r.headers["x-content-type-options"] == "nosniff"
