"""Fábrica de routers CRUD para el panel admin (con auditoría)."""

from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..audit import audit
from ..auth import require_admin
from ..database import get_db
from ..schemas import make_update

Hook = Callable[[Any, dict, Session], None]


def _default_apply(obj: Any, data: dict, db: Session) -> None:
    for k, v in data.items():
        setattr(obj, k, v)


def crud_router(
    path: str,
    model: type,
    schema_in: type[BaseModel],
    schema_out: type[BaseModel],
    order_by: tuple = (),
    apply: Hook = _default_apply,
    allow_create: bool = True,
    on_delete: Callable[[Any], None] | None = None,
    on_saved: Callable[[Any], None] | None = None,
) -> APIRouter:
    router = APIRouter(prefix=f"/{path}", tags=[f"admin:{path}"])
    schema_update = make_update(schema_in)

    def get_or_404(db: Session, item_id: int):
        obj = db.get(model, item_id)
        if obj is None:
            raise HTTPException(404, "No encontrado")
        return obj

    def commit(db: Session, obj: Any):
        try:
            db.commit()
        except IntegrityError as e:
            db.rollback()
            # Sin detalles de la BD al cliente.
            raise HTTPException(409, "Ya existe un registro con esos datos o hay datos relacionados.") from e
        db.refresh(obj)
        return obj

    @router.get("", response_model=list[schema_out])
    def list_items(db: Session = Depends(get_db)):
        stmt = select(model).order_by(*order_by, model.id)
        return db.scalars(stmt).all()

    @router.get("/{item_id}", response_model=schema_out)
    def get_item(item_id: int, db: Session = Depends(get_db)):
        return get_or_404(db, item_id)

    if allow_create:

        @router.post("", response_model=schema_out, status_code=201)
        def create_item(
            body: schema_in,  # type: ignore[valid-type]
            request: Request,
            db: Session = Depends(get_db),
            usuario: str = Depends(require_admin),
        ):
            obj = model()
            apply(obj, body.model_dump(), db)
            db.add(obj)
            commit(db, obj)
            audit(db, request, usuario, "crear", path, obj.id)
            if on_saved:
                on_saved(obj)
            return obj

    @router.patch("/{item_id}", response_model=schema_out)
    def update_item(
        item_id: int,
        body: schema_update,  # type: ignore[valid-type]
        request: Request,
        db: Session = Depends(get_db),
        usuario: str = Depends(require_admin),
    ):
        obj = get_or_404(db, item_id)
        data = body.model_dump(exclude_unset=True)
        nulos = [k for k, v in data.items() if v is None and k in schema_update.__no_nulos__]
        if nulos:
            raise HTTPException(422, f"Estos campos no pueden ser nulos: {', '.join(nulos)}")
        apply(obj, data, db)
        commit(db, obj)
        audit(db, request, usuario, "editar", path, item_id, "campos: " + ", ".join(sorted(data)))
        if on_saved:
            on_saved(obj)
        return obj

    @router.delete("/{item_id}", status_code=204)
    def delete_item(
        item_id: int,
        request: Request,
        db: Session = Depends(get_db),
        usuario: str = Depends(require_admin),
    ):
        obj = get_or_404(db, item_id)
        db.delete(obj)
        db.commit()
        if on_delete:
            on_delete(obj)
        audit(db, request, usuario, "borrar", path, item_id)

    return router
