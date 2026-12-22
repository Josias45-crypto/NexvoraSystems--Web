"""Portadas/ranuras de imagen en /public/site, enlaces de los problemas y barrido de cobertura (0009)."""
import importlib.util
from pathlib import Path

from app.database import SessionLocal
from app.models import Media

_ruta = Path(__file__).resolve().parent.parent / "migrations" / "versions" / "0009_cobertura_y_problemas.py"
_spec = importlib.util.spec_from_file_location("mig0009", _ruta)
mig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mig)


def _media(uso, archivo):
    with SessionLocal() as db:
        db.add(Media(archivo=archivo, tipo="image/webp", uso=uso))
        db.commit()


def test_portadas_y_problemas_en_site(client):
    site = client.get("/api/public/site").json()
    assert site["portadas"] == {} or isinstance(site["portadas"], dict)
    _media("portada_nosotros", "t-portada-nos-1.webp")
    _media("portada_nosotros", "t-portada-nos-2.webp")  # gana la más reciente
    _media("fondo_cta", "t-fondo-cta.webp")
    _media("problema_caja-y-stock-a-ojo", "t-prob-caja.webp")
    site = client.get("/api/public/site").json()
    assert site["portadas"]["portada_nosotros"] == "/uploads/t-portada-nos-2.webp"
    assert site["portadas"]["fondo_cta"] == "/uploads/t-fondo-cta.webp"
    assert not any(k.startswith("problema_") for k in site["portadas"])
    assert site["problemas_imagenes"]["caja-y-stock-a-ojo"] == "/uploads/t-prob-caja.webp"


def test_seed_problemas_con_enlace(client):
    filas = [l.split("|") for l in client.get("/api/public/site").json()["textos"]["problemas"].split("\n")]
    assert len(filas) == 6 and all(len(f) == 4 and f[3].strip().startswith("/") for f in filas)


def test_barrido_cobertura():
    b = mig._barrer
    assert b("Atendemos presencial en Huánuco y Tocache, y online en todo el Perú.") == "Desde Huánuco llegamos a todo el Perú."
    assert b("Software. Atención presencial en Huánuco y Tocache, y online en todo el Perú. Diagnóstico gratis.") == (
        "Software. Desde Huánuco llegamos a todo el Perú. Diagnóstico gratis.")
    assert b("empresa: atendemos de forma presencial en Huánuco y Tocache, y online en todo el Perú.") == (
        "empresa: desde Huánuco llegamos a todo el Perú.")
    assert b("Presencial en Huánuco y Tocache; online en todo el Perú.") == "Desde Huánuco llegamos a todo el Perú."
    assert b("atendemos presencial en Huánuco y Tocache y de forma remota en todo el Perú.") == "desde Huánuco llegamos a todo el Perú."
    assert b("Atiende a negocios y empresas en Huánuco y Tocache (presencial) y en todo el Perú (online).") == (
        "Atiende a negocios y empresas. Desde Huánuco llegamos a todo el Perú.")
    assert b("Tienda en línea y pago en línea") == "Tienda en línea y pago en línea"


def test_destinos_problemas():
    out = mig._con_destinos("Mensajes sin responder | a | b\nOtro | c | d\nCaja y stock a ojo | a | b | /x")
    assert out.split("\n") == ["Mensajes sin responder | a | b | /servicios/bot-ia", "Otro | c | d", "Caja y stock a ojo | a | b | /x"]


def test_seed_portadas_problemas_y_articulos(client):
    site = client.get("/api/public/site").json()
    assert site["portadas"]["portada_contacto"] == "/uploads/portada-contacto.webp"
    assert site["portadas"]["portada_productos"] == "/uploads/portada-productos.webp"
    assert site["portadas"]["portada_novedades"] == "/uploads/portada-novedades.webp"
    assert len(site["problemas_imagenes"]) >= 6
    assert site["problemas_imagenes"]["tareas-repetitivas"] == "/uploads/problema-tareas-repetitivas.webp"
    assert client.get("/uploads/problema-tareas-repetitivas.webp").status_code == 200
    posts = client.get("/api/public/posts").json()["items"]
    assert posts and all(p["imagen_url"] and p["imagen_url"].startswith("/uploads/novedad-") for p in posts)


def test_seed_portadas_una_sola_vez(client):
    import seed
    from app.models import Post, Setting

    with SessionLocal() as db:
        for im in db.query(Media).filter(Media.uso == "problema_caja-y-stock-a-ojo").all():
            db.delete(im)
        post = db.query(Post).first()
        post.imagen = None
        db.query(Setting).filter(Setting.clave == f"seed_media_novedad_{post.slug}").first().valor = "1"
        db.commit()
    seed.run()
    with SessionLocal() as db:
        assert db.query(Media).filter(Media.uso == "problema_caja-y-stock-a-ojo").count() == 0
        assert db.query(Post).first().imagen_id is None
