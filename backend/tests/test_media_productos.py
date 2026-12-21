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
    assert len(list(Path(seed.SEED_MEDIA).glob("*.webp"))) == 15


def test_servicio_boticasalud_usa_imagenes_nuevas(client):
    imgs = client.get("/api/public/services/boticasalud").json()["imagenes"]
    assert imgs and all(u.startswith("/uploads/producto-boticasalud-") for u in imgs)
