"""Imágenes de productos sembradas (seed_media/) y expuestas en /api/public/site."""
from pathlib import Path

import seed
from app.database import SessionLocal
from app.models import Media


def test_productos_traen_imagenes_webp(client):
    prods = {p["slug"]: p for p in client.get("/api/public/site").json()["productos"]}
    assert len(prods["boticasalud"]["imagenes"]) == 2
    assert all(u.startswith("/uploads/producto-") and u.endswith(".webp") for p in prods.values() for u in p["imagenes"])
    assert all(p["imagenes"] for p in prods.values())
    assert client.get(prods["auramoda"]["imagenes"][0]).status_code == 200


def test_seed_no_pisa_ni_duplica(client):
    with SessionLocal() as db:
        n = db.query(Media).count()
    seed.run()
    with SessionLocal() as db:
        assert db.query(Media).count() == n
    assert len(list(Path(seed.SEED_MEDIA).glob("producto-*.webp"))) == 15


def test_servicio_boticasalud_usa_imagenes_nuevas(client):
    imgs = client.get("/api/public/services/boticasalud").json()["imagenes"]
    assert imgs and all(u.startswith("/uploads/producto-boticasalud-") for u in imgs)


def test_servicios_con_imagen_y_banner(client):
    site = client.get("/api/public/site").json()
    sv = {x["slug"]: x for x in site["servicios"]}
    for slug in ["bot-ia", "automatizacion", "landing-page", "web-corporativa", "sistema-a-medida"]:
        assert sv[slug]["imagen"] == f"/uploads/servicio-{slug}.webp"
        assert client.get(sv[slug]["imagen"]).status_code == 200
        assert client.get(f"/api/public/services/{slug}").json()["imagenes"][0] == sv[slug]["imagen"]
    assert sv["boticasalud"]["imagen"].startswith("/uploads/producto-boticasalud-")
    assert site["banner_servicios"] == "/uploads/banner-servicios.webp"


def test_seed_servicios_una_sola_vez(client):
    with SessionLocal() as db:
        for im in db.query(Media).filter(Media.uso == "servicio_bot-ia").all():
            db.delete(im)
        db.commit()
    seed.run()  # ya sembrada: no vuelve a crearla
    with SessionLocal() as db:
        assert db.query(Media).filter(Media.uso == "servicio_bot-ia").count() == 0
